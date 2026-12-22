#!/usr/bin/env python3
"""Build only explicitly approved static EU-OSS pages; no network calls."""
import argparse
import collections
import hashlib
import html
import json
from pathlib import Path
import shutil

STATES = ('Merged', 'Open', 'Closed without merge')
ASSETS = {'colors.css':'a596baedf6ed1df8bfafc2e87947fc065f37db48','logo.svg':'3a0122a6c3c24ac0dcf9d3c5f24d0f189223dd1b','logo-dark.svg':'a571f95cea932110379af8885de99835379ad0f8','ikurrina.svg':'85c9d9475b59bde5aaaa6a7a9739d11ce480e324','favicon.svg':'e078dcea296056ddda4e240098b4d99c8b15d331'}
LANGS = {'eu':'','es':'es/','en':'en/'}
COPY = {
'eu': dict(skip='Joan edukira',nav=['Ekarpenak','Metodologia','Tresnak'],kicker='Euskara · Software librea',title='Software librea, euskaraz ere.',intro='Software librean euskararen presentzia zabaltzeko ekimena. Itzulpen erabilgarriak, berrikuspen arduratsua eta proiektu irekiekin lankidetza.',cta='Ikusi ekarpenak',stats='Ekarpenak',statsintro='Proiektu irekietara bidalitako lokalizazio-ekarpenen egoera.',labels=['Guztira','Integratuta','Irekita','Integratu gabe itxita'],note='GitHub-eko erregistroaren egoera. Integratuta egoteak ez du esan nahi itzulpena bertsio publiko batean kaleratu denik.',method='Nola egiten dugu lan?',methodintro='Jatorrizko proiektuaren arauak eta hizkuntza-kalitatea lehenesten ditugu.',steps=[('Esparrua hautatu','Proiektuaren arauak, hizkuntza-estaldura eta jatorrizko katalogoa aztertu.'),('Itzulpena prestatu','Adimen artifizialaren laguntzaz, glosarioa eta testuingurua erabiliz.'),('Berrikusi','Itzulpena jatorrizko testuarekin alderatu eta zalantzak argitu.'),('Pertsonalki onartu','Arduradunak itzulpena berrikusi eta argitaratu aurretik onartzen du.'),('Baliozkotu','Egiturazko egiaztapenak eta dagozkion proba teknikoak egin.'),('Jarraipena egin','Proiektuen arduradunen iritziak eta aldaketak kontuan hartu.')],tools='Tresnak',toolsintro='Egiaztapen errepikagarriak eta jarraipen automatizatua.',toolitems=[('JSON','Katalogoen baliozkotzea','Gakoak, leku-markak, formatua eta fitxategien osotasuna egiaztatzeko Python tresna. Ez du hizkuntza-berrikuspena ordezkatzen.'),('GitHub Actions','Ekarpenen jarraipena','Ekarpenen egoera automatikoki eguneratzen da. Ez da adimen artifizialaren krediturik behar.')],privacy='Pribatutasuna',privacytext='Webgune estatiko honek ez du analitika-tresnarik, jarraipen-koderik, erabiltzaile-konturik edo kanpoko letra-tiporik erabiltzen. Ekarpenen kopuru agregatuak baino ez dira erakusten. GitHub Pages ostalaritza-zerbitzuak bere pribatutasun-politika du.',footer='Euskara Open Source · Ekimen independentea'),
'es': dict(skip='Ir al contenido',nav=['Contribuciones','Metodología','Herramientas'],kicker='Euskera · Software libre',title='Software libre, también en euskera.',intro='Una iniciativa para ampliar la presencia del euskera en el software libre. Traducciones útiles, revisión cuidadosa y colaboración con proyectos abiertos.',cta='Ver contribuciones',stats='Contribuciones',statsintro='Estado de las contribuciones de localización enviadas a proyectos abiertos.',labels=['Total','Integradas','Abiertas','Cerradas sin integrar'],note='Estado del registro de GitHub. Una contribución integrada no implica que la traducción ya se haya publicado en una versión distribuida.',method='¿Cómo trabajamos?',methodintro='Priorizamos las reglas de cada proyecto y la calidad lingüística.',steps=[('Seleccionar el alcance','Revisar las normas del proyecto, la cobertura de idiomas y el catálogo original.'),('Preparar la traducción','Con asistencia de IA, un glosario técnico y el contexto de la interfaz.'),('Revisar','Contrastar la traducción con el original y resolver dudas.'),('Aprobar personalmente','La persona responsable revisa y aprueba las traducciones antes de publicarlas.'),('Validar','Ejecutar comprobaciones estructurales y las pruebas técnicas aplicables.'),('Mantener','Atender las observaciones de los mantenedores y los cambios posteriores.')],tools='Herramientas',toolsintro='Comprobaciones reproducibles y seguimiento automatizado.',toolitems=[('JSON','Validación de catálogos','Herramienta Python para comprobar claves, placeholders, formato e integridad de archivos. No sustituye la revisión lingüística.'),('GitHub Actions','Seguimiento de contribuciones','El estado de las contribuciones se actualiza automáticamente, sin utilizar créditos de IA.')],privacy='Privacidad',privacytext='Esta web estática no utiliza analítica, código de seguimiento, cuentas de usuario ni fuentes externas. Solo muestra recuentos agregados de contribuciones. El alojamiento en GitHub Pages está sujeto a su propia política de privacidad.',footer='Euskara Open Source · Iniciativa independiente'),
'en': dict(skip='Skip to content',nav=['Contributions','Methodology','Tools'],kicker='Basque · Open source',title='Open-source software, in Basque too.',intro='An initiative to expand the availability of Basque in open-source software through useful translations, careful review and collaboration with upstream projects.',cta='Explore contributions',stats='Contributions',statsintro='Status of localization contributions submitted to open-source projects.',labels=['Total','Merged','Open','Closed without merge'],note='Status from the GitHub register. A merged contribution does not necessarily mean that the translation has shipped in a release.',method='How we work',methodintro='Upstream rules and language quality come first.',steps=[('Select scope','Check project rules, language coverage and the original catalog.'),('Draft translations','Use AI assistance, a technical glossary and interface context.'),('Review','Compare translations with the source and resolve uncertainties.'),('Approve personally','The project coordinator reviews and approves translations before publication.'),('Validate','Run structural checks and applicable technical tests.'),('Maintain','Follow maintainer feedback and subsequent upstream changes.')],tools='Tools',toolsintro='Reproducible checks and automated follow-up.',toolitems=[('JSON','Catalog validation','A Python tool for checking keys, placeholders, formatting and file integrity. It does not replace linguistic review.'),('GitHub Actions','Contribution tracking','Contribution status is refreshed automatically without consuming AI credits.')],privacy='Privacy',privacytext='This static site uses no analytics, tracking scripts, user accounts or external fonts. It displays only aggregate contribution counts. GitHub Pages hosting is subject to its own privacy policy.',footer='Euskara Open Source · Independent initiative')}

def aggregate(data):
    if type(data) is not dict or data.get('schema') != 1 or type(data.get('prs')) is not list: raise ValueError('Unexpected tracking schema')
    counts=collections.Counter(); seen=set()
    for pr in data['prs']:
        if type(pr) is not dict or pr.get('state') not in STATES or type(pr.get('repo')) is not str or type(pr.get('number')) is not int or pr['number']<1: raise ValueError('Invalid tracked contribution')
        key=(pr['repo'].casefold(),pr['number'])
        if key in seen: raise ValueError('Duplicate tracked contribution')
        seen.add(key);counts[pr['state']]+=1
    return [len(seen),*(counts[x] for x in STATES)]

EXTRA = {
    "eu": [
        "Biltegiak",
        "Euskara",
        "Gaztelania",
        "Batutako PRak. Hizkuntzak izenburuaren arabera zenbatu dira. PR elebidunak bi hizkuntzetan ageri dira.",
        "Botoia sakatu ala gailua berrabiarazi?",
        "Tado CEren gaztelaniazko jarraibide batean, «reinicia» hitzak zalantza sortzen zuen. Mantentzailearekin argitu ondoren, zer botoi sakatu eta noiz askatu zehaztu genuen. Euskarazko bertsioan, beta.3 erreferentziako 839 testuak itzuli genituen."
    ],
    "es": [
        "Repositorios",
        "Euskera",
        "Castellano",
        "PR fusionadas. Los idiomas se cuentan según el título. Las PR bilingües figuran en ambos idiomas.",
        "¿Pulsar un botón o reiniciar el dispositivo?",
        "En Tado CE, «reinicia» podía llevar a apagar y encender el dispositivo. Tras consultarlo con el mantenedor, indicamos qué botón mantener pulsado y cuándo soltarlo. En euskera tradujimos los 839 textos de referencia de la beta.3."
    ],
    "en": [
        "Repositories",
        "Basque",
        "Spanish",
        "Merged PRs. Language counts reflect title mentions. Bilingual PRs appear in both language totals.",
        "Press a button or restart the device?",
        "In Tado CE, the Spanish instruction could be read as a request to power-cycle the device. After checking with the maintainer, we named the button and described when to release it. For Basque, we translated all 839 strings in the beta.3 reference."
    ]
}


def coverage(data):
    merged = [pr for pr in data['prs'] if pr['state'] == 'Merged']
    values = [len({pr['repo'].casefold() for pr in merged})]
    if merged and all(isinstance(pr.get('title_languages'), list) for pr in merged):
        values.extend(sum(code in pr['title_languages'] for pr in merged)
                      for code in ('eu', 'es'))
    return values


def page(lang,counts,metrics=()):
    labels = EXTRA[lang]
    cards = ''.join(f'<div class="stat"><strong>{value}</strong><span>{html.escape(label)}</span></div>'
                    for label, value in zip(labels[:3], metrics))
    note = labels[3] if len(metrics) == 3 else labels[3].split('.')[0] + '.'

    t=COPY[lang];e=html.escape;prefix='' if lang=='eu' else '../';nav=''.join(f'<a href="#{s}">{e(v)}</a>' for s,v in zip(('contributions','method','tools'),t['nav']));langs=''.join(f'<a lang="{l}" hreflang="{l}" href="{prefix}{p}index.html"'+(' aria-current="page"' if l==lang else '')+f'>{l.upper()}</a>' for l,p in LANGS.items());stats=''.join(f'<div class="stat"><strong>{n}</strong><span>{e(label)}</span></div>' for label,n in zip(t['labels'],counts));steps=''.join(f'<article class="step"><small>{i:02d}</small><h3>{e(h)}</h3><p>{e(p)}</p></article>' for i,(h,p) in enumerate(t['steps'],1));tools=''.join(f'<article class="tool"><code>{e(tag)}</code><h3>{e(h)}</h3><p>{e(p)}</p></article>' for tag,h,p in t['toolitems']);assets=prefix+'assets/'
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'"><meta name="description" content="{e(t['intro'])}"><title>Euskara Open Source · EU-OSS</title><link rel="icon" href="{assets}favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{assets}style.css"></head>
<body><a class="skip" href="#content">{e(t['skip'])}</a><header><div class="wrap nav"><a class="word" href="{prefix}index.html"><img src="{assets}favicon.svg" alt="" width="37" height="37">EU-OSS</a><nav class="navlinks" aria-label="EU-OSS">{nav}</nav><nav class="langs" aria-label="EU / ES / EN">{langs}</nav></div></header>
<main id="content"><section class="hero"><div class="wrap hero-grid"><div><div class="kicker">{e(t['kicker'])}</div><h1>{e(t['title'])}</h1><p class="lead">{e(t['intro'])}</p><a class="cta" href="#contributions">{e(t['cta'])} <span aria-hidden="true">↓</span></a></div><div class="hero-art"><img class="flag" src="{assets}ikurrina.svg" alt="" width="95" height="53"><picture><source media="(prefers-color-scheme: dark)" srcset="{assets}logo-dark.svg"><img src="{assets}logo.svg" alt="Euskara Open Source · EU-OSS" width="780" height="290"></picture><div class="caption">EUSKARA · OPEN SOURCE · L10N</div></div></div></section>
<section class="section" id="contributions"><div class="wrap"><h2>{e(t['stats'])}</h2><p class="sub">{e(t['statsintro'])}</p><div class="stats">{stats}</div><p class="note">{e(t['note'])}</p><div class="stats">{cards}</div><p class="note">{e(note)}</p></div></section>
<section class="section"><div class="wrap"><h2>{e(labels[4])}</h2><p class="sub">{e(labels[5])}</p></div></section>
<section class="section" id="method"><div class="wrap"><h2>{e(t['method'])}</h2><p class="sub">{e(t['methodintro'])}</p><div class="steps">{steps}</div></div></section>
<section class="section" id="tools"><div class="wrap"><h2>{e(t['tools'])}</h2><p class="sub">{e(t['toolsintro'])}</p><div class="tools">{tools}</div></div></section>
<section class="section"><div class="wrap"><div class="privacy"><h2>{e(t['privacy'])}</h2><p>{e(t['privacytext'])}</p></div></div></section></main><footer><div class="wrap"><p>{e(t['footer'])}</p><p>Software librea, euskaraz ere.</p></div></footer></body></html>'''

def safe_read(root,relative):
    path=root/relative
    if path.resolve()!=path or not path.is_file() or path.stat().st_size>4_000_000: raise ValueError('Unexpected input path or size')
    return path.read_bytes()

def build(root,out):
    root=root.resolve();out=out.absolute()
    if out.exists() or out.is_symlink(): raise ValueError('Output must be a new directory')
    data=json.loads(safe_read(root,'tracking/status.json'))
    counts=aggregate(data)
    files={}
    for name,expected in ASSETS.items():
        b=safe_read(root,'brand/'+name)
        if hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()!=expected: raise ValueError('Brand asset changed: '+name)
        files['assets/'+name]=b
    files['assets/style.css']=safe_read(root,'site/style.css')
    for lang,p in LANGS.items(): files[p+'index.html']=page(lang,counts,coverage(data)).encode()
    files['.nojekyll']=b''
    out.mkdir(parents=True,exist_ok=False)
    for name,b in files.items():
        path=out/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
    return counts

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);a=p.parse_args();print('PUBLIC_BUILD:',build(a.root,a.output))
