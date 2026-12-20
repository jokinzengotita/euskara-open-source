#!/usr/bin/env python3
"""Read the public PR allowlist in CONTRIBUTIONS.md; publish only metadata."""
import collections
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / 'CONTRIBUTIONS.md'
STATUS = ROOT / 'tracking' / 'status.json'
OWNER = 'jokinzengotita'
STATES = ('Merged', 'Open', 'Closed without merge')
PR_RE = re.compile(r'https://github\.com/([A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+)/pull/([1-9][0-9]*)\b')
API = 'https://api.github.com'


def allowlist(md):
    found = PR_RE.findall(md)
    keys = [(repo.lower(), int(n)) for repo, n in found]
    if not keys or len(keys) != len(set(keys)) or any('opengym' in repo or repo.split('/')[0] == OWNER for repo, n in keys):
        raise ValueError('Empty, duplicate, or excluded PR in register')
    return sorted(((repo, int(n)) for repo, n in found), key=lambda x: (x[0].lower(), x[1]))


def api(path, page_list=False, key=None):
    if not path.startswith('/repos/'):
        raise ValueError('Only repository GET endpoints are allowed')
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not token:
        raise RuntimeError('No GitHub token available')
    data = []
    for page in range(1, 21):
        url = API + path
        if page_list:
            url += ('&' if '?' in path else '?') + f'per_page=100&page={page}'
        req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'EU-OSS-contribution-tracker'})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                obj = json.load(resp)
                next_page = 'rel="next"' in resp.headers.get('Link', '')
        except urllib.error.HTTPError as e:
            raise RuntimeError(f'GitHub HTTP {e.code} for {path}') from None
        if not page_list:
            return obj
        chunk = obj[key] if key else obj
        if not isinstance(chunk, list):
            raise ValueError('Unexpected list response')
        data.extend(chunk)
        if not next_page:
            return data
    raise RuntimeError('Pagination limit exceeded: ' + path)


def latest(items, key):
    selected = {}
    for item in items:
        k = key(item)
        if k not in selected or (item.get('id', 0), item.get('run_attempt', 0)) > (selected[k].get('id', 0), selected[k].get('run_attempt', 0)):
            selected[k] = item
    return list(selected.values())


def ci_state(checks, statuses, runs):
    flags = set()
    for item in checks + runs:
        s, c = item.get('status'), item.get('conclusion')
        if c in ('failure', 'timed_out', 'startup_failure', 'stale'):
            flags.add('failure')
        elif c == 'action_required' or s in ('waiting', 'action_required', 'requested'):
            flags.add('action_required')
        elif c == 'cancelled':
            flags.add('cancelled')
        elif s != 'completed':
            flags.add('pending')
        elif c == 'success':
            flags.add('success')
        elif c in ('neutral', 'skipped'):
            flags.add('neutral_or_skipped')
        else:
            flags.add('unknown')
    for item in statuses:
        s = item.get('state')
        flags.add({'error': 'failure', 'failure': 'failure', 'pending': 'pending', 'success': 'success'}.get(s, 'unknown'))
    return sorted(flags or {'no_checks_reported'})


def inspect(repo, number, get=api):
    prefix = f'/repos/{repo}'
    p = get(f'{prefix}/pulls/{number}')
    if p.get('number') != number or (p.get('user') or {}).get('login', '').lower() != OWNER:
        raise ValueError(f'Unexpected PR author/number: {repo}#{number}')
    if p.get('base', {}).get('repo', {}).get('private') is not False:
        raise ValueError(f'Not a confirmed public repository: {repo}')
    state = 'Merged' if p.get('merged') is True else {'open': 'Open', 'closed': 'Closed without merge'}.get(p.get('state'))
    if not state:
        raise ValueError('Unknown PR state')
    row = {'repo': repo, 'number': number, 'state': state}
    if state != 'Open':
        return row
    sha = p.get('head', {}).get('sha', '')
    if not re.fullmatch('[0-9a-f]{40}', sha):
        raise ValueError('Invalid head SHA')
    row.update(head=sha, comments=p.get('comments'), review_comments=p.get('review_comments'), mergeability={True: 'mergeable', False: 'conflict'}.get(p.get('mergeable'), 'unknown'), draft=bool(p.get('draft')))
    # Optional signals may be unavailable to a repository-scoped token. Never turn
    # missing data into a passing status, or copy external comment bodies.
    try:
        reviews = get(f'{prefix}/pulls/{number}/reviews', True)
        row['reviews'] = len(reviews)
        row['review_latest'] = max((x.get('submitted_at') or '' for x in reviews), default='')
        reviewer_states = {}
        for x in sorted(reviews, key=lambda x: (x.get('submitted_at') or '', x.get('id', 0))):
            who = (x.get('user') or {}).get('login')
            if who and x.get('state') in ('APPROVED', 'CHANGES_REQUESTED', 'DISMISSED'):
                reviewer_states[who] = x['state']
        row['changes_requested'] = sum(s == 'CHANGES_REQUESTED' for s in reviewer_states.values())
    except (RuntimeError, ValueError, KeyError) as e:
        row.update(reviews=None, review_latest=None, changes_requested=None)
        print(f'Review signal unavailable: {repo}#{number}', file=sys.stderr)
    signals = []
    unavailable = False
    for path, key in ((f'{prefix}/commits/{sha}/check-runs?filter=latest', 'check_runs'),
                      (f'{prefix}/commits/{sha}/statuses', None),
                      (f'{prefix}/actions/runs?head_sha={sha}&event=pull_request', 'workflow_runs')):
        try:
            signals.append(get(path, True, key))
        except (RuntimeError, ValueError, KeyError):
            unavailable = True
            signals.append([])
            print(f'CI signal unavailable: {repo}#{number}', file=sys.stderr)
    checks, statuses, runs = signals
    flags = set(ci_state(latest(checks, lambda x: (x.get('name'), (x.get('app') or {}).get('id'))), latest(statuses, lambda x: x.get('context')), latest(runs, lambda x: x.get('workflow_id'))))
    if unavailable:
        flags.discard('no_checks_reported')
        flags.add('unknown')
    row['ci'] = sorted(flags)
    return row


def render(rows, date):
    groups = {s: [x for x in rows if x['state'] == s] for s in STATES}
    lines = ['# Contribution register', '', f'Status snapshot updated on **{date}** using the GitHub API for the explicitly tracked PRs of [jokinzengotita](https://github.com/jokinzengotita). This includes earlier localization work collected retrospectively for the initiative, not a claim that the initiative already had this name when those PRs were opened. Unrelated OpenGym development is excluded.', '', '| Status | PRs |', '|---|---:|']
    lines += [f'| {s} | {len(groups[s])} |' for s in STATES]
    lines += [f'| Total | {len(rows)} |', '', 'These are GitHub statuses, not a count certified by a third-party program. Merged PRs are not necessarily released yet. Follow the links for live status, scope, reviews and upstream decisions. Historical contributions differ in size and validation coverage.', '', 'The register is the explicit tracking allowlist. Add new localization PR links here after publication; unrelated activity is never imported automatically.', '']
    for state, group in groups.items():
        lines += [f'## {state}', '', '| Repository | Pull requests |', '|---|---|']
        by_repo = collections.defaultdict(list)
        for x in group:
            by_repo[x['repo']].append(x['number'])
        for repo, numbers in sorted(by_repo.items(), key=lambda x: x[0].lower()):
            links = ', '.join(f'[#{n}](https://github.com/{repo}/pull/{n})' for n in sorted(numbers))
            lines.append(f'| [{repo}](https://github.com/{repo}) | {links} |')
        lines.append('')
    return '\n'.join(lines)


def summarize(rows, previous):
    old = {(x['repo'].lower(), x['number']): x for x in previous}
    changed = [x for x in rows if old.get((x['repo'].lower(), x['number'])) != x]
    lines = ['## EU-OSS contribution tracking', '', f'Tracked: {len(rows)} · Merged: {sum(x["state"] == "Merged" for x in rows)} · Open: {sum(x["state"] == "Open" for x in rows)} · Closed without merge: {sum(x["state"] == "Closed without merge" for x in rows)}', '', f'Changed records: {len(changed)}', '']
    for x in changed:
        key = (x['repo'].lower(), x['number'])
        old_x = old.get(key, {})
        fields = ', '.join(k for k in x if x[k] != old_x.get(k))
        lines.append(f'- [{x["repo"]}#{x["number"]}](https://github.com/{x["repo"]}/pull/{x["number"]}): {x["state"]}; changed: {fields}')
    lines += ['', '### Open PRs requiring inspection', '']
    for x in rows:
        if x['state'] != 'Open':
            continue
        reasons = []
        if x['mergeability'] != 'mergeable':
            reasons.append(x['mergeability'])
        if x['changes_requested']:
            reasons.append('changes requested')
        if x['reviews'] is None:
            reasons.append('review signal unavailable')
        reasons += [c for c in x['ci'] if c in ('failure', 'action_required', 'unknown', 'cancelled')]
        if reasons:
            lines.append(f'- [{x["repo"]}#{x["number"]}](https://github.com/{x["repo"]}/pull/{x["number"]}): {", ".join(reasons)}')
    return '\n'.join(lines) + '\n'



def discovery_candidates(items, refs):
    approved = {(repo.lower(), n) for repo, n in refs}
    found = set()
    for item in items:
        match = PR_RE.fullmatch(item.get('html_url', ''))
        if not match or (item.get('user') or {}).get('login', '').lower() != OWNER:
            continue
        repo, n = match.group(1), int(match.group(2))
        if (repo.lower(), n) in approved or 'opengym' in repo.lower() or repo.lower().startswith(OWNER + '/'):
            continue
        if not re.search(r'\b(translation[s]?|locali[sz]ation|basque|spanish|euskara|i18n|l10n)\b', item.get('title', ''), re.I):
            continue
        found.add((repo.lower(), n))
    return sorted(found)


def discover(refs):
    # Unauthenticated search is deliberately restricted to public results.
    since = (dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=90)).isoformat()
    items = []
    for page in range(1, 11):
        query = urllib.parse.urlencode({'q': f'is:pr author:{OWNER} created:>={since}', 'per_page': 100, 'page': page})
        request = urllib.request.Request(API + '/search/issues?' + query, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'EU-OSS-tracker'})
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
            more = 'rel="next"' in response.headers.get('Link', '')
        if data['incomplete_results'] or data['total_count'] > 1000:
            raise ValueError('Incomplete discovery search')
        items.extend(data['items'])
        if not more:
            if len(items) != data['total_count']:
                raise ValueError('Discovery count changed during pagination')
            return discovery_candidates(items, refs)
    raise ValueError('Discovery pagination limit exceeded')


def discovery_summary(refs):
    try:
        missing = discover(refs)
    except (OSError, ValueError, KeyError):
        return '\n### Unregistered PR discovery\n\nDiscovery unavailable; manual registration still required.\n'
    lines = ['\n### Unregistered PR discovery', '', f'{len(missing)} potential localization PRs require explicit registration (last 90 days).']
    lines.extend(f'- [{repo}#{n}](https://github.com/{repo}/pull/{n})' for repo, n in missing)
    return '\n'.join(lines) + '\n'


def main():
    md = REGISTER.read_text(encoding='utf-8')
    refs = allowlist(md)
    previous = json.loads(STATUS.read_text(encoding='utf-8'))['prs'] if STATUS.exists() else []
    rows = [inspect(repo, n) for repo, n in refs]  # mandatory failures stop before any writes
    # A previously known merge must never be downgraded silently.
    old = {(x['repo'].lower(), x['number']): x['state'] for x in previous}
    for row in rows:
        if old.get((row['repo'].lower(), row['number'])) == 'Merged' and row['state'] != 'Merged':
            raise ValueError('Previously merged PR changed unexpectedly')
    date = dt.datetime.now(dt.timezone.utc).date().isoformat()
    new_md = render(rows, date)
    # Preserve the snapshot date unless the actual register changes.
    normalized = lambda s: re.sub(r'\*\*\d{4}-\d{2}-\d{2}\*\*', '**DATE**', s, count=1)
    if normalized(md) != normalized(new_md):
        REGISTER.write_text(new_md, encoding='utf-8')
    status = json.dumps({'schema': 1, 'prs': rows}, ensure_ascii=False, indent=2) + '\n'
    if not STATUS.exists() or STATUS.read_text(encoding='utf-8') != status:
        STATUS.parent.mkdir(exist_ok=True)
        STATUS.write_text(status, encoding='utf-8')
    summary = summarize(rows, previous) + discovery_summary(refs)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(summary)
    print(summary)


if __name__ == '__main__':
    main()
