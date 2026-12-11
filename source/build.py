"""Build the CIE II Study OS.

Outputs (relative to the website folder):
  Semester5_CIE2_Study_Guide.html and index.html  – the interactive single-page app
  build/print/<CODE>_print.html                    – print-engineered A4 edition per subject
  pdfs/<CODE>_..._CIE2_Guide.pdf + pdfs/manifest.js – vector PDFs rendered with Playwright

Usage:  python source/build.py            (web + print HTML + PDFs)
        python source/build.py --no-pdf   (skip Playwright)
"""
import os, sys, time
from base64 import b64encode
from pathlib import Path
from studyos import *
import studyos
from lastmin import read_lastmin, lastmin_document, LASTMIN_NAMES

ROOT = work.parent
BUILD = ROOT / 'build' / 'print'
PDFS = ROOT / 'pdfs'

def intel_html():
    matrix, cuts, sources = [], [], []
    for code, items in courses.items():
        name, desc, pages, cie, see, first, cuts_text = items
        matrix.append([f'<a href="#/{code}/plan">{code}</a>', esc(cie), esc(see), esc(first)])
        cuts.append([code, cuts_text])
    cluster_rows = []
    for kind, code, title, note, tid in clusters:
        badge = '🔥 High-Yield' if kind == 'REPEAT' else 'Syllabus priority'
        cluster_rows.append([code, f'<div class="cluster-name"><span class="pill">{badge}</span>{linked_topic(tid, title)}</div>', esc(note)])
    return ('<details class="intel-box"><summary><strong>Exam intelligence across all seven subjects</strong>'
            '<span>verified CIE II patterns, SEE schemes, repeated clusters, archive counts and scope decisions</span></summary>'
            + table(['Course', 'Verified CIE II pattern', 'SEE scheme and observed splits', 'First practice'], matrix, 'exam-pattern', True)
            + '<h3>Question clusters worth practising</h3>'
            + table(['Course', 'Question cluster', 'Paper evidence and practice focus'], cluster_rows, 'cluster-table', True)
            + '<h3>Archive frequency by topic</h3>'
            + table(['Course', 'Matched papers', 'Matched parts', 'Most frequent current-scope tags'], evidence_counts())
            + '<h3>Scope decisions</h3>' + table(['Course', 'How older material maps to the current outline'], cuts)
            + '</details>')

def build():
    capture_sources()
    drills, sheet = read_recall()
    mocks = read_papers()
    sps = {code: subject_parts(code, sheet, drills, mocks) for code in codes}
    css = fonts_css() + '\n' + read('guide.css') + '\n' + read('guide.css.more') + '\n' + read('app.css')
    cards = ''.join(home_card(code, sps[code]) for code in codes)
    subjects = ''.join(subject_section(code, sps[code]) for code in codes)
    options = ''.join(f'<option value="{code}">{code} · {esc(courses[code][0])}</option>' for code in codes)
    total = sum(len(sp['topics']) for sp in sps.values())
    display = b64encode((work / 'archivo.woff2').read_bytes()).decode()
    screen = read('screen.css').replace('ARCHIVO_DATA', display)
    scripts = '\n'.join(read(name) for name in ('guide.js', 'crystal.js', 'motion.js'))
    fields = {'CSS': css + '\n' + screen, 'JS': scripts,
              'CODES': ' · '.join(codes), 'COURSES': str(len(codes)), 'FLASHCARDS': str(sum(sp['cards'] for sp in sps.values())),
              'CARDS': cards, 'SUBJECTS': subjects, 'INTEL': intel_html(),
              'OPTIONS': options, 'TOPIC-COUNT': str(total),
              'PDFMAP': json.dumps({c: f'pdfs/{n}' for c, n in PDF_NAMES.items()})}
    html = re.sub(r'@@([A-Z-]+)@@', lambda m: fields[m[1]], read('layout.html'))
    html = html.replace('</head>', '<!-- Bundled component license notices\n' + read('license-notices.txt').replace('--', '—') + '\n-->\n</head>', 1)
    return html, sps, css

def write_print(sps, css):
    BUILD.mkdir(parents=True, exist_ok=True)
    out = {}
    for code in codes:
        path = BUILD / f'{code}_print.html'
        path.write_text(print_document(code, sps[code], css), encoding='utf-8')
        out[code] = path
    return out

HEADER = ('<div style="font:600 7px/1 Helvetica,Arial,sans-serif;letter-spacing:.06em;color:#78716c;width:100%;'
          'padding:0 11mm;display:flex;justify-content:space-between"><span>{code} · {name}</span><span>CIE II STUDY GUIDE · UNITS 3–5</span></div>')
FOOTER = ('<div style="font:600 7px/1 Helvetica,Arial,sans-serif;color:#78716c;width:100%;padding:0 11mm;'
          'display:flex;justify-content:space-between"><span>Ramaiah Institute of Technology · Semester 5</span>'
          '<span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')

def write_lastmin(css):
    out = BUILD.parent / 'lastmin'
    out.mkdir(parents=True, exist_ok=True)
    data, tex = read_lastmin()
    paths = {}
    for code in codes:
        path = out / f'{code}_lastmin.html'
        path.write_text(lastmin_document(code, data, tex, css), encoding='utf-8')
        paths[code] = path
    return paths

def render_pdfs(prints, lastmins={}):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('! Playwright is not installed. Run setup.bat (Windows) or: pip install -r source/requirements.txt && python -m playwright install chromium')
        return []
    local = ROOT / '.playwright-browsers'
    if local.exists() and 'PLAYWRIGHT_BROWSERS_PATH' not in os.environ:
        os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(local)
    PDFS.mkdir(exist_ok=True)
    done = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            jobs = [(c, p, PDF_NAMES[c], courses[c][0]) for c, p in prints.items()]
            jobs += [(c, p, LASTMIN_NAMES[c], courses[c][0] + ' · LAST-MINUTE') for c, p in lastmins.items()]
            for code, path, fname, title in jobs:
                t = time.time()
                page.goto(path.resolve().as_uri(), wait_until='load')
                page.evaluate('document.fonts.ready')
                page.emulate_media(media='print')
                target = PDFS / fname
                page.pdf(path=str(target), format='A4', print_background=True, prefer_css_page_size=True,
                         outline=True, tagged=True, display_header_footer=True,
                         header_template=HEADER.format(code=code, name=esc(title)), footer_template=FOOTER)
                done.append(code)
                print(f'  pdf  {target.relative_to(ROOT)}  {target.stat().st_size / 1e6:.2f} MB  {time.time() - t:.1f}s')
            browser.close()
    except Exception as exc:
        msg = str(exc).splitlines()[0]
        print(f'! PDF rendering skipped: {msg}\n  Install the browser once with:  python -m playwright install chromium')
    return done

if __name__ == '__main__':
    html, sps, css = build()
    for name in ('Semester5_CIE2_Study_Guide.html', 'index.html'):
        (ROOT / name).write_text(html, encoding='utf-8')
    prints = write_print(sps, css)
    lastmins = write_lastmin(fonts_css() + '\n' + read('guide.css') + '\n' + read('guide.css.more') + '\n' + read('app.css'))
    n_ma = sum(len(t['mas']) for sp in sps.values() if sp['acts'] for t in sp['acts']['topics'].values())
    print(f'web  {ROOT.name}/Semester5_CIE2_Study_Guide.html + index.html | {sum(len(s["topics"]) for s in sps.values())} topics, '
          f'{n_ma} master answers, {len((ROOT / "index.html").read_bytes()):,} bytes')
    print(f'print {len(prints)} files in build/print/')
    done = [] if '--no-pdf' in sys.argv else render_pdfs(prints, lastmins)
    import ml_workbook
    ml_workbook.OUT.parent.mkdir(parents=True, exist_ok=True)
    ml_workbook.OUT.write_text(ml_workbook.document(), encoding='utf-8')
    if '--no-pdf' not in sys.argv:
        try:
            ml_workbook.render_pdf()
        except Exception as exc:
            print(f'! Workbook PDF skipped: {str(exc).splitlines()[0]}')
    if done or (PDFS / 'manifest.js').exists():
        PDFS.mkdir(exist_ok=True)
        built = sorted(c for c in codes if (PDFS / PDF_NAMES[c]).exists())
        quick = sorted(c for c in codes if (PDFS / LASTMIN_NAMES[c]).exists())
        (PDFS / 'manifest.js').write_text('window.PDF_MANIFEST = ' + json.dumps(built) + ';\n'
                                          'window.LASTMIN_MANIFEST = ' + json.dumps(quick) + ';\n', encoding='utf-8')
        print(f'pdf  manifest lists {len(built)} guide PDFs + {len(quick)} last-minute PDFs')
