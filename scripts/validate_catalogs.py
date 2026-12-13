#!/usr/bin/env python3
"""Conservative JSON locale comparison. No network, writes or translation approval."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import unicodedata as ud

VERSION = '1.0.1'
MAX_BYTES = 16 * 1024 * 1024
MAX_DEPTH = 100
NAMED = re.compile(r'\{[A-Za-z_][\w.-]*(?:![rsa])?(?::[^{}]+)?\}|\{\d+(?::[^{}]+)?\}')
MUSTACHE = re.compile(r'\{\{\s*[\w.:-]+\s*\}\}')
PRINTF = re.compile(r'%%|%(?:\([\w.]+\)|\d+\$)?[-+#0 ]*\d*(?:\.\d+)?[diouxXeEfFgGcrsa]')
REF = re.compile(r'\[%key:[^\]\n]+%\]')
CODE = re.compile(r'`+[^`\n]+`+')
URL = re.compile(r'https?://[^\s<>"`]+')
TAG = re.compile(r'</?[A-Za-z][A-Za-z0-9:-]*(?:\s+[^<>]*?)?\s*/?>|<!--.*?-->', re.S)
MD_LINK = re.compile(r'\]\(([^)\n]+)\)')
INVISIBLE = {'Cf', 'Cc', 'Cs'}

class Invalid(ValueError):
    pass

def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise Invalid('duplicate JSON key')
        result[key] = value
    return result

def reject_constant(_):
    raise Invalid('non-standard JSON number')

def safe_read(root, name):
    p = Path(name)
    if p.is_absolute() or '..' in p.parts or not p.parts:
        raise Invalid('catalog path must be relative and cannot traverse')
    path = root / p
    for part in [path, *path.parents]:
        if part == root:
            break
        if part.is_symlink():
            raise Invalid('symlinks are not supported')
    if not path.is_file() or not path.resolve().is_relative_to(root):
        raise Invalid('not a regular catalog within the root')
    with path.open('rb') as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise Invalid('catalog exceeds size limit')
    return raw

def metadata(raw):
    return {'size': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha1': hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()}

def parse(raw):
    try:
        data = json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_constant=reject_constant)
    except (UnicodeError, json.JSONDecodeError, RecursionError, Invalid, ValueError):
        raise Invalid('invalid UTF-8/JSON, duplicate key, or unsupported numeric/depth limit') from None
    if not isinstance(data, dict):
        raise Invalid('root must be a JSON object')
    return data

def pointer(path):
    return ''.join('/' + str(s).replace('~','~0').replace('/','~1') for s in path)

def issue(out, level, code, path=()):
    out.append({'severity': level, 'code': code, 'path': pointer(path)})

def invisible(s):
    return Counter(c for c in s if ud.category(c) in INVISIBLE and c not in '\n\r\t')

def inspect_tree(value, out, casefold=False, path=()):
    if len(path) > MAX_DEPTH:
        raise Invalid('catalog nesting exceeds limit')
    if isinstance(value, dict):
        seen = set()
        for k, v in value.items():
            norm = ud.normalize('NFC', k)
            lookup = norm.casefold() if casefold else norm
            if lookup in seen:
                issue(out,'error','key_normalization_collision',path+(k,))
            seen.add(lookup)
            if norm != k or invisible(k):
                issue(out,'review','unusual_key_unicode',path+(k,))
            inspect_tree(v,out,casefold,path+(k,))
    elif isinstance(value,list):
        for i,v in enumerate(value):
            inspect_tree(v,out,casefold,path+(i,))
    elif isinstance(value,str):
        if any(ud.category(c)=='Cs' for c in value):
            issue(out,'error','unpaired_surrogate',path)
        if value != ud.normalize('NFC',value):
            issue(out,'review','non_nfc_text',path)

def named_tokens(s):
    # Protect simple interpolation. Anything resembling other brace grammar is escalated.
    found = []
    def collect(m):
        found.append(m.group())
        return ' '
    rest = MUSTACHE.sub(collect,s)
    rest = NAMED.sub(collect,rest)
    return Counter(found), bool('{' in rest or '}' in rest)

def edge(s):
    return (re.match(r'\s*',s).group(), re.search(r'\s*$',s).group())

def string_checks(a,b,out,path):
    if a.strip() and not b.strip():
        issue(out,'error','empty_translation',path)
    a_tokens,a_complex = named_tokens(a)
    b_tokens,b_complex = named_tokens(b)
    if a_complex or b_complex:
        issue(out,'review','unsupported_brace_grammar',path)
    if a_tokens != b_tokens:
        issue(out,'error','named_placeholder_mismatch',path)
    # Positional printf tokens may not be rearranged safely. Explicitly named/indexed
    # tokens can be reordered, but their multiplicities and full specifications must match.
    x,y=PRINTF.findall(a),PRINTF.findall(b)
    def positional(ts):
        return [t for t in ts if not re.match(r'%(?:\([\w.]+\)|\d+\$)',t)]
    if Counter(x)!=Counter(y) or positional(x)!=positional(y):
        issue(out,'error','printf_placeholder_mismatch',path)
    for rx,code in [(REF,'ha_reference'),(CODE,'inline_code'),(URL,'url'),(MD_LINK,'markdown_link')]:
        if Counter(rx.findall(a)) != Counter(rx.findall(b)):
            issue(out,'error',code+'_mismatch',path)
    if TAG.findall(a)!=TAG.findall(b):
        issue(out,'review','html_markup_changed',path)
    # Count common formatting markers only; this is not a Markdown parser.
    for mark in ('**','__','```','~~','`'):
        if a.count(mark)!=b.count(mark):
            issue(out,'review','markdown_marker_changed',path)
            break
    if edge(a)!=edge(b):
        issue(out,'review','edge_whitespace_changed',path)
    if any(a.count(c)!=b.count(c) for c in ('\n','\r','\t')):
        issue(out,'review','control_spacing_changed',path)
    if invisible(a)!=invisible(b):
        issue(out,'review','invisible_character_changed',path)

def compare(a,b,out,path=(),partial=False):
    if type(a) is not type(b):
        issue(out,'error','type_mismatch',path)
    elif isinstance(a,dict):
        for k in sorted(a.keys()-b.keys()):
            issue(out,'notice' if partial else 'error','missing_key',path+(k,))
        for k in sorted(b.keys()-a.keys()):
            issue(out,'error','unexpected_key',path+(k,))
        for k in sorted(a.keys()&b.keys()):
            compare(a[k],b[k],out,path+(k,),partial)
    elif isinstance(a,list):
        if len(a)!=len(b):
            issue(out,'error','array_length_mismatch',path)
        for i,(x,y) in enumerate(zip(a,b)):
            compare(x,y,out,path+(i,),partial)
    elif isinstance(a,str):
        string_checks(a,b,out,path)
    elif a!=b:
        issue(out,'error','non_string_value_changed',path)

def validate(root,source,candidate,partial=False,casefold=False,base=None):
    result={'source':source,'candidate':candidate,'issues':[],'source_base_verified':False}
    out=result['issues']
    try:
        # Canonicalize the caller-selected root once, including macOS /var aliases.
        # Descendant symlinks remain forbidden in safe_read.
        root = Path(root).resolve(strict=True)
        if not root.is_dir():
            raise Invalid('root must be a directory')
        a,b=safe_read(root,source),safe_read(root,candidate)
        if (root/source).resolve()==(root/candidate).resolve():
            raise Invalid('source and candidate must differ')
        result.update(source_bytes=metadata(a),candidate_bytes=metadata(b))
        if base:
            # Exact full commit ID only; no shell or ref interpolation.
            if not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}',base):
                raise Invalid('base must be a full lowercase commit ID')
            gitroot=subprocess.check_output(['git','-C',str(root),'rev-parse','--show-toplevel'],stderr=subprocess.DEVNULL,text=True).strip()
            if Path(gitroot).resolve()!=root:
                raise Invalid('root must be the git worktree root when using --base')
            original=subprocess.check_output(['git','-C',str(root),'show',base+':'+Path(source).as_posix()],stderr=subprocess.DEVNULL)
            if original!=a:
                raise Invalid('source differs from pinned base')
            result['source_base_verified']=True
        aa,bb=parse(a),parse(b)
        inspect_tree(aa,out,casefold)
        inspect_tree(bb,out,casefold)
        compare(aa,bb,out,partial=partial)
    except (Invalid,OSError,subprocess.SubprocessError,RecursionError) as e:
        # Avoid emitting raw file contents or untrusted subprocess output.
        out.append({'severity':'error','code':'input_blocked','detail':str(e) if isinstance(e,Invalid) else type(e).__name__})
    result['status']='BLOCKED' if any(i['severity']=='error' for i in out) else 'REVIEW_REQUIRED' if any(i['severity']=='review' for i in out) else 'STRUCTURAL_PASS'
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path)
    p.add_argument('--pair',nargs=2,action='append',required=True,metavar=('SOURCE','CANDIDATE'))
    p.add_argument('--base',help='optional exact upstream commit ID; verifies source bytes')
    p.add_argument('--locale',required=True)
    p.add_argument('--allow-partial',action='store_true',help='ONLY if upstream explicitly supports partial catalogs')
    p.add_argument('--case-insensitive-keys',action='store_true',help='ONLY if upstream lookup is case-insensitive')
    args=p.parse_args(argv)
    root=args.root.resolve()
    results=[validate(root,*pair,args.allow_partial,args.case_insensitive_keys,args.base) for pair in args.pair]
    status='BLOCKED' if any(r['status']=='BLOCKED' for r in results) else 'REVIEW_REQUIRED' if any(r['status']=='REVIEW_REQUIRED' for r in results) else 'STRUCTURAL_PASS'
    report={'schema':1,'validator_version':VERSION,'python':platform.python_version(),'locale':args.locale,'base':args.base,'allow_partial':args.allow_partial,'case_insensitive_keys':args.case_insensitive_keys,'status':status,'results':results,'limitations':['No linguistic approval, upstream policy, locale registration, native tests, ICU grammar, full markup parsing, generic technical literal or secret scanning.','Git blob SHA-1 is calculated from exact file bytes; not a claim about a SHA-256 Git repository.','Source pin is only verified when --base is supplied.']}
    print(json.dumps(report,indent=2,ensure_ascii=True,allow_nan=False))
    return {'STRUCTURAL_PASS':0,'BLOCKED':1,'REVIEW_REQUIRED':2}[status]

if __name__=='__main__':
    sys.exit(main())
