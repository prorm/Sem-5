"""Last-minute sheets: most-asked questions + by-heart model answers, one bold A4 PDF per subject."""
from build_parts import esc, work, read, codebox, re, json, units
from studyos import md, render_tex, ACCENTS, courses, LASTMIN_NAMES, master_answer


def read_lastmin():
    subjects, cur = {}, None
    for raw in read('lastmin.data').splitlines():
        if not raw.strip() or raw.startswith('#'):
            continue
        kind, _, rest = raw.partition('|')
        if kind == 'SUBJECT':
            c, tag = rest.split('|', 1)
            cur = subjects[c] = dict(tag=tag, rules=[], strip=[], qs=[])
        elif kind == 'RULE': cur['rules'].append(rest)
        elif kind == 'STRIP': cur['strip'].append(rest.split('|', 1))
    for code, subj in subjects.items():
        subj['qs'] = acts_questions(code) if code == 'CI51' else read_last(code)
    tex = sorted({p[1].split('|')[0] for s in subjects.values() for q in s['qs'] for p in q['ma']['parts'] if p[0] == 'FORMULA'})
    return subjects, render_tex(tex)

def read_last(code):
    qs, q, buf = [], None, None
    for raw in (work / f'{code}.last').read_text(encoding='utf-8-sig').splitlines():
        if buf is not None:
            if raw == 'ENDCODE':
                q['ma']['parts'].append(('CODE', (buf[0], buf[1], buf[2]))); buf = None
            else:
                buf[2].append(raw)
            continue
        if not raw.strip() or raw.startswith('#'):
            continue
        kind, _, rest = raw.partition('|')
        if kind == 'Q':
            stars, seen, unit, marks, text = rest.split('|', 4)
            q = dict(stars=stars, seen=seen, unit=unit, marks=marks, ma=dict(q=text, marks=int(re.findall(r'\d+', marks)[-1]), parts=[], twists=[]))
            qs.append(q)
        elif kind == 'CODE':
            label, lang = rest.split('|', 1)
            buf = (label, lang, [])
        elif kind == 'TWIST': q['ma']['twists'].append(rest)
        elif kind == 'ENDQ': q = None
        elif kind in ('DEF', 'SKETCH', 'GRID', 'PT', 'TT', 'TH', 'TR', 'OUT', 'FORMULA', 'END', 'FIG'):
            q['ma']['parts'].append((kind, rest))
        else:
            raise ValueError(f'{code}.last: {raw[:70]}')
    return qs

def acts_questions(code):
    from studyos import read_acts, positions
    acts = read_acts(code)
    qs = []
    for tid, t in acts['topics'].items():
        unit = next(f'U{n}' for (c, n), (_, _, rec) in units.items() if c == code for _, x, _ in rec if x == tid)
        seen = ' · '.join(p[0].replace(' · ', ' ', 1) for p in t['pyq'][:3])
        for ma in t['mas']:
            qs.append(dict(stars='★' * t['stars'] + '☆' * (3 - t['stars']), seen=seen, unit=unit, marks=f'{ma["marks"]}M', ma=ma))
    order = {'U3': 0, 'U4': 1, 'U5': 2}
    return sorted(qs, key=lambda q: (order[q['unit']], -q['stars'].count('★')))

def _q(n, q, tex):
    sheet = master_answer('', q['ma'], tex)
    hot = ' hot' if q['stars'].count('★') == 3 else ''
    return (f'<article class="lm-q{hot}" id="q{n}"><header class="lm-qh"><span class="lm-n">Q{n:02}</span>'
            f'<div class="lm-meta"><span class="lm-stars">{q["stars"]}</span><span class="lm-pill">{esc(q["unit"])}</span>'
            f'<span class="lm-pill mk">{esc(q["marks"])}</span><span class="lm-seen">Seen in: {esc(q["seen"])}</span></div>'
            f'<h2>{esc(q["ma"]["q"])}</h2></header>{sheet}</article>')

LM_CSS = r'''
@page {size:A4 portrait;margin:12mm 11mm}
* {-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important;box-sizing:border-box}
body.lm {margin:0;background:#fff;color:#1C1917;font:9.4pt/1.45 var(--body)}
.lm h1,.lm h2,.lm h3 {font-family:var(--display);letter-spacing:-.02em;margin:0}
.lm-cover {position:relative;border-radius:14px;overflow:hidden;color:#fff;padding:9mm 9mm 8mm;
  background:radial-gradient(120% 140% at 100% 0%,color-mix(in srgb,var(--accent) 85%,#fff) 0%,var(--accent) 38%,#1C1917 100%)}
.lm-cover::after {content:"";position:absolute;right:-18mm;top:-18mm;width:70mm;height:70mm;border-radius:50%;border:1.2mm solid rgba(255,255,255,.14);box-shadow:0 0 0 9mm rgba(255,255,255,.05)}
.lm-kick {font:700 7.4pt var(--mono);letter-spacing:.2em;opacity:.85}
.lm-cover h1 {font-size:34pt;line-height:.95;margin:2.5mm 0 1.5mm}
.lm-cover h1 em {display:block;font-style:italic;font-weight:500;font-size:17pt;opacity:.92;margin-top:1.5mm}
.lm-cover p {margin:0;max-width:150mm;font-size:10pt;opacity:.95}
.lm-stats {display:flex;gap:3mm;margin-top:4mm;flex-wrap:wrap}
.lm-stats span {background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);border-radius:99px;padding:1mm 3mm;font:700 7.6pt var(--mono)}
.lm-how {display:grid;grid-template-columns:repeat(3,1fr);gap:2.5mm;margin:3.5mm 0}
.lm-how div {border:1px solid #E7E5E4;border-radius:10px;padding:2mm 2.6mm;background:#FAF8F5}
.lm-how b {display:block;font:700 7pt var(--mono);letter-spacing:.12em;color:var(--accent)}
.lm-sec {font:700 8pt var(--mono);letter-spacing:.16em;color:var(--accent);margin:4mm 0 2mm;display:flex;align-items:center;gap:2mm}
.lm-sec::after {content:"";flex:1;height:1px;background:color-mix(in srgb,var(--accent) 35%,#E7E5E4)}
.lm-rules {display:grid;grid-template-columns:repeat(3,1fr);gap:2.5mm}
.lm-rules div {border-left:1.2mm solid var(--accent);background:color-mix(in srgb,var(--accent) 7%,#fff);border-radius:0 8px 8px 0;padding:2mm 2.6mm;font-size:8.6pt}
.lm-strip {display:grid;grid-template-columns:1fr 1fr;gap:1.6mm 3mm}
.lm-strip div {display:grid;grid-template-columns:22mm 1fr;gap:2mm;border:1px dashed color-mix(in srgb,var(--accent) 40%,#E7E5E4);border-radius:8px;padding:1.4mm 2.2mm;break-inside:avoid;font-size:8.5pt}
.lm-strip b {font:700 7.3pt var(--mono);color:var(--accent);text-transform:uppercase;letter-spacing:.04em;padding-top:.4mm}
.lm-cards {margin-top:2mm}
.lm-card {border:1px solid #E7E5E4;border-radius:12px;padding:3mm 3.4mm 2.6mm;margin:0 0 3.2mm;break-inside:avoid;page-break-inside:avoid;position:relative;background:#fff}
.lm-card.hot {border-color:color-mix(in srgb,var(--accent) 40%,#E7E5E4);box-shadow:inset 1.4mm 0 0 var(--accent)}
.lm-card header {display:flex;gap:3mm;align-items:center;margin-bottom:1mm}
.lm-n {font:600 21pt/1 var(--display);color:var(--accent);min-width:10mm}
.lm-meta {display:flex;gap:1.5mm;align-items:center;flex-wrap:wrap}
.lm-stars {color:#B91C1C;font-size:9pt;letter-spacing:.05em}
.lm-pill {font:700 6.8pt var(--mono);border:1px solid #E7E5E4;border-radius:99px;padding:.4mm 1.8mm;color:#57534E}
.lm-pill.mk {color:#047857;background:#ECFDF5;border-color:#A7F3D0}
.lm-seen {font:600 6.8pt var(--mono);color:#78716C}
.lm-card h3 {font-size:12pt;line-height:1.25;margin:.5mm 0 1.6mm}
.lm-pts {margin:0;padding:0;list-style:none}
.lm-pts li {position:relative;padding:.55mm 0 .55mm 5mm;border-bottom:1px dotted #E7E5E4}
.lm-pts li:last-child {border-bottom:0}
.lm-pts li::before {content:"";position:absolute;left:.6mm;top:2.1mm;width:2.2mm;height:2.2mm;border-radius:.6mm;border:1.2px solid var(--accent);background:color-mix(in srgb,var(--accent) 12%,#fff)}
.lm strong.kw {font-weight:700;background:linear-gradient(transparent 60%,color-mix(in srgb,var(--accent) 26%,transparent) 0)}
.lm code {font:500 8pt var(--mono);background:#F5F5F4;border-radius:3px;padding:0 .8mm}
.lm-flow {display:flex;flex-wrap:wrap;align-items:center;gap:1.2mm;margin:1.4mm 0 1.8mm;padding:1.8mm;border-radius:9px;background:color-mix(in srgb,var(--accent) 6%,#FAF8F5)}
.lm-flow span {background:#fff;border:1.2px solid var(--accent);border-radius:6px;padding:.8mm 2mm;font:600 8pt var(--body)}
.lm-flow i {font-style:normal;color:var(--accent);font-weight:700}
.lm-table {width:100%;border-collapse:collapse;margin:1.2mm 0 1.6mm;font-size:8.2pt}
.lm-table th {background:color-mix(in srgb,var(--accent) 12%,#fff);text-align:left;padding:1mm 1.6mm}
.lm-table td {border-bottom:1px solid #E7E5E4;padding:.9mm 1.6mm;vertical-align:top}
.lm-table td:first-child {font-weight:700}
.lm-formula {background:color-mix(in srgb,var(--accent) 6%,#fff);border:1px solid #E7E5E4;border-radius:8px;padding:1.2mm;text-align:center;margin:1.4mm 0;font-size:9pt}
.lm-formula .katex-mathml {display:none}
.lm-tip {margin:1.6mm 0 0;background:#FEF9C3;border:1px solid #FDE68A;border-radius:7px;padding:1.1mm 2.2mm;font-size:8.5pt;transform:rotate(-.25deg)}
.lm-tip b {font:700 6.8pt var(--mono);letter-spacing:.12em;color:#A16207;margin-right:2mm}
.lm .codebox {background:#18181b;color:#f3f0ef;border-radius:8px;margin:1.4mm 0;break-inside:avoid}
.lm .codebar {display:flex;justify-content:space-between;padding:.8mm 2mm;border-bottom:1px solid #38383b;font:500 6.8pt var(--mono)}
.lm .codebar .copy {display:none}
.lm .codebox pre {margin:0;padding:1.4mm 2mm;white-space:pre-wrap;overflow-wrap:anywhere}
.lm .codebox code {background:none;font:7.3pt/1.32 var(--mono);color:inherit;padding:0}
.lm-q {margin:0 0 5mm}
.lm-q + .lm-q {break-before:page;page-break-before:always}
.lm-qh {display:grid;grid-template-columns:auto 1fr;gap:1mm 3.5mm;align-items:center;padding:2.6mm 3.4mm;border-radius:12px;
  background:linear-gradient(120deg,#1C1917,color-mix(in srgb,var(--accent) 80%,#1C1917));color:#fff;break-after:avoid;page-break-after:avoid}
.lm-qh .lm-n {color:#fff;font-size:20pt;grid-row:span 2}
.lm-qh .lm-pill {color:#fff;border-color:rgba(255,255,255,.35)}
.lm-qh .lm-pill.mk {background:#ECFDF5;color:#047857}
.lm-qh .lm-stars {color:#FCD34D}
.lm-qh .lm-seen {color:rgba(255,255,255,.78)}
.lm-qh h2 {font-size:12.5pt;line-height:1.25;margin:0;grid-column:2}
.lm .ma-sheet {margin-top:2.2mm}
.lm .ma-q {display:none}
.lm .ma-head {margin-bottom:1mm}
.lm-toc {columns:2;column-gap:6mm;font-size:8.6pt;margin:0;padding-left:0;list-style:none}
.lm-toc li {break-inside:avoid;padding:.8mm 0;border-bottom:1px dotted #E7E5E4;display:grid;grid-template-columns:9mm 1fr auto;gap:1.5mm}
.lm-toc b {font:700 8pt var(--mono);color:var(--accent)}
.lm-toc span.u {font:700 7pt var(--mono);color:#78716C}
.lm-front {break-after:page;page-break-after:always}
.lm-end {margin-top:4mm;border-radius:12px;padding:4mm 5mm;color:#fff;background:linear-gradient(120deg,#1C1917,var(--accent));break-inside:avoid}
.lm-end h2 {font-size:16pt;margin-bottom:1.5mm}
.lm-end ol {margin:0;padding-left:5mm;font-size:9pt}
'''

def lastmin_document(code, data, tex, css):
    name = courses[code][0]
    accent, wash = ACCENTS[code]
    s = data[code]
    qs = s['qs']
    n3 = sum(q['stars'].count('★') == 3 for q in qs)
    units_ = sorted({q['unit'] for q in qs})
    rules = ''.join(f'<div>{md(r)}</div>' for r in s['rules'])
    strip = ''.join(f'<div><b>{esc(k)}</b><span>{md(v)}</span></div>' for k, v in s['strip'])
    cards = ''.join(_q(i, q, tex) for i, q in enumerate(qs, 1))
    toc = ''.join(f'<li><b>Q{i:02}</b><span>{esc(q["ma"]["q"])}</span><span class="u">{q["unit"]} · {esc(q["marks"])}</span></li>' for i, q in enumerate(qs, 1))
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<title>{code} · Last-Minute Sheet</title><style>{css}\n{LM_CSS}</style></head>'
            f'<body class="lm" style="--accent:{accent};--wash:{wash}">'
            f'<header class="lm-cover"><div class="lm-kick">LAST-MINUTE SHEET · CIE II · UNITS 3–5</div>'
            f'<h1>{code}<em>{esc(name)}</em></h1><p>{esc(s["tag"])}</p>'
            f'<div class="lm-stats"><span>{len(qs)} MOST-ASKED QUESTIONS</span><span>{n3} × ★★★</span>'
            f'<span>{" · ".join(units_)}</span><span>FULL MODEL ANSWERS + DIAGRAMS</span></div></header>'
            '<div class="lm-front">'
            '<div class="lm-how"><div><b>1 · READ</b>Read the answer once; say every highlighted keyword aloud.</div>'
            '<div><b>2 · DRAW</b>Redraw the exam sketch from memory in under 90 seconds.</div>'
            '<div><b>3 · WRITE</b>Cover the page and write definition + points; check the [nM] tags.</div></div>'
            f'<div class="lm-sec">GOLDEN RULES FOR THE HALL</div><div class="lm-rules">{rules}</div>'
            f'<div class="lm-sec">MEMORISE THIS STRIP</div><div class="lm-strip">{strip}</div>'
            f'<div class="lm-sec">QUESTIONS IN THIS SHEET</div><ol class="lm-toc">{toc}</ol></div>'
            f'<div class="lm-cards">{cards}</div>'
            '<section class="lm-end"><h2>Walking into the hall</h2><ol>'
            '<li>Read all questions once; pick the two you can draw.</li>'
            '<li>Definition → diagram → bold keywords → one example, for every part.</li>'
            '<li>Leave 5 minutes to underline keywords and label diagrams.</li></ol></section>'
            '</body></html>')
