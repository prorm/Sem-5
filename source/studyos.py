"""Study OS assembly: 3-act topics, subject workspaces, mocks, flashcards and print editions."""
from build_practice import *
import build_parts as parts
from sims import sim_html
import json, re, subprocess

ACCENTS = {'CI51': ('#B45309', '#FFF7ED'), 'CI52': ('#4338CA', '#EEF2FF'), 'CI53': ('#1D4ED8', '#EFF6FF'), 'CI54': ('#0F766E', '#F0FDFA'),
           'AL58': ('#7E22CE', '#FAF5FF'), 'CIE554': ('#C2410C', '#FFF1EE'), 'CIAEC59': ('#3F6212', '#F7FEE7')}
PDF_NAMES = {'CI51': 'CI51_Big_Data_CIE2_Guide.pdf', 'CI52': 'CI52_AI_Agents_CIE2_Guide.pdf', 'CI53': 'CI53_Machine_Learning_CIE2_Guide.pdf',
             'CI54': 'CI54_SE_MLOps_CIE2_Guide.pdf', 'AL58': 'AL58_RM_IPR_CIE2_Guide.pdf',
             'CIE554': 'CIE554_Full_Stack_CIE2_Guide.pdf', 'CIAEC59': 'CIAEC59_DevOps_CIE2_Guide.pdf'}
SIM_OF = {}
WORKBOOK_NAMES = {'CI53': 'CI53_Machine_Learning_Numericals_Workbook.pdf'}
LASTMIN_NAMES = {'CI51': 'CI51_Big_Data_Last_Minute.pdf', 'CI52': 'CI52_AI_Agents_Last_Minute.pdf', 'CI53': 'CI53_Machine_Learning_Last_Minute.pdf',
                 'CI54': 'CI54_SE_MLOps_Last_Minute.pdf', 'AL58': 'AL58_RM_IPR_Last_Minute.pdf',
                 'CIE554': 'CIE554_Full_Stack_Last_Minute.pdf', 'CIAEC59': 'CIAEC59_DevOps_Last_Minute.pdf'}

# ------------------------------------------------------------------ inline markup
def md(text):
    s = esc(text)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong class="kw">\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])', r'<em>\1</em>', s)
    return s

def render_tex(items):
    if not items:
        return {}
    out = subprocess.run(['node', str(work / 'render-math.cjs')], input=json.dumps(items),
                         encoding='utf-8', capture_output=True, check=True)
    return dict(zip(items, json.loads(out.stdout)))

# ------------------------------------------------------------------ .acts parser
def read_acts(code):
    path = work / f'{code}.acts'
    if not path.exists():
        return None
    acts = dict(topics={}, plan=[], cold=[], bonus=[], bank=[], cards=[], pattern='')
    topic = ma = bank = None
    code_buf = None
    for raw in path.read_text(encoding='utf-8-sig').splitlines():
        if code_buf is not None:
            if raw == 'ENDCODE':
                target, label, lang = code_buf['target'], code_buf['label'], code_buf['lang']
                target.append(('CODE', (label, lang, code_buf['lines'])))
                code_buf = None
            else:
                code_buf['lines'].append(raw)
            continue
        if not raw.strip() or raw.startswith('#'):
            continue
        kind, _, rest = raw.partition('|')
        f = rest.split('|')
        if kind == 'PATTERN': acts['pattern'] = rest
        elif kind == 'PLAN': acts['plan'].append(f)
        elif kind == 'COLD': acts['cold'].append(rest)
        elif kind == 'BONUS': acts['bonus'].append(f)
        elif kind == 'CARD': acts['cards'].append(f)
        elif kind == 'TOPIC':
            topic = acts['topics'][rest] = dict(stars=2, weight='', types=[], arch=[], pyq=[], sim=None, trap='', mas=[])
            bank = None
        elif kind == 'STARS': topic['stars'] = int(rest)
        elif kind == 'WEIGHT': topic['weight'] = rest
        elif kind == 'TYPES': topic['types'] = f
        elif kind == 'ARCH': topic['arch'].append(f)
        elif kind == 'PYQ': topic['pyq'].append(f)
        elif kind == 'SIM': topic['sim'] = rest
        elif kind == 'TRAP': topic['trap'] = rest
        elif kind == 'MA':
            ma = dict(q=f[0], marks=int(f[1]), parts=[], twists=[])
            topic['mas'].append(ma)
        elif kind == 'TWIST': ma['twists'].append(rest)
        elif kind == 'ENDMA': ma = None
        elif kind == 'BANK':
            bank = dict(title=f[0], src=f[1], marks=f[2], parts=[])
            acts['bank'].append(bank)
        elif kind in ('BQ', 'BNOTE'): bank['parts'].append((kind, rest))
        elif kind == 'CODE':
            target = ma['parts'] if ma is not None else bank['parts']
            code_buf = dict(target=target, label=f[0], lang=f[1], lines=[])
        elif kind in ('DEF', 'SKETCH', 'PT', 'TT', 'TH', 'TR', 'OUT', 'FORMULA', 'END'):
            ma['parts'].append((kind, rest))
        else:
            raise ValueError(f'{code}.acts: {raw[:60]}')
    tex = [p[1].split('|')[0] for t in acts['topics'].values() for m in t['mas'] for p in m['parts'] if p[0] == 'FORMULA']
    acts['tex'] = render_tex(sorted(set(tex)))
    for tid, t in acts['topics'].items():
        for m in t['mas']:
            got = sum(int(p[1].split('|')[0]) for p in m['parts'] if p[0] == 'PT')
            got += sum(int(x) for p in m['parts'] if p[0] in ('END', 'TT') for x in re.findall(r'\[(\d+)M', p[1]))
            got += sum(int(x) for p in m['parts'] if p[0] == 'CODE' for x in re.findall(r'\[(\d+)M', p[1][0]))
            assert got == m['marks'], (code, tid, m['q'][:40], got)
    return acts

# ------------------------------------------------------------------ exam-sketch diagram (top → bottom, auto height)
def sketch_svg(labels, edges):
    n = len(labels)
    back = [(a, b) for a, b in edges if b <= a]
    edges = [(a, b) for a, b in edges if b > a]
    indeg = [0] * n
    for a, b in edges:
        indeg[b] += 1
    level = [0] * n
    ready = [i for i in range(n) if indeg[i] == 0]
    order = []
    while ready:
        i = ready.pop(0)
        order.append(i)
        for a, b in edges:
            if a == i:
                level[b] = max(level[b], level[a] + 1)
                indeg[b] -= 1
                if indeg[b] == 0:
                    ready.append(b)
    rows = {}
    for i in range(n):
        rows.setdefault(level[i], []).append(i)
    W, gap = 560, 14
    pos = {}
    chain = all(len(v) == 1 for v in rows.values()) and n <= 5
    if chain:
        bw = (W - gap * (n + 1)) / n
        wrapped = {i: textwrap.wrap(labels[i], width=max(10, int(bw / 6.6)), break_long_words=False) for i in range(n)}
        bh = 16 + 14 * max(len(w) for w in wrapped.values())
        for i in range(n):
            pos[i] = (gap + level[i] * (bw + gap), 10, bw, bh, wrapped[i])
        y = 10 + bh + 26
    else:
        y = 10
        for lv in sorted(rows):
            items = rows[lv]
            bw = min(300, (W - gap * (len(items) + 1)) / len(items))
            wrapped = {i: textwrap.wrap(labels[i], width=max(12, int(bw / 6.9)), break_long_words=False) for i in items}
            bh = 16 + 14 * max(len(w) for w in wrapped.values())
            total = len(items) * bw + (len(items) - 1) * gap
            x0 = (W - total) / 2
            for k, i in enumerate(items):
                pos[i] = (x0 + k * (bw + gap), y, bw, bh, wrapped[i])
            y += bh + 26
    H = y - 16 + (30 if chain and back else 0)
    out = [f'<svg class="sketch" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="{esc(" → ".join(labels), quote=True)}">'
           '<defs><marker id="sk-tip" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10z" fill="currentColor"/></marker></defs>']
    for a, b in edges:
        ax, ay, aw, ah, _ = pos[a]
        bx, by, bw, bh, _ = pos[b]
        if chain:
            x1, y1, x2, y2 = ax + aw, ay + ah / 2, bx - 3, by + bh / 2
        elif by > ay:
            x1, y1, x2, y2 = ax + aw / 2, ay + ah, bx + bw / 2, by - 3
        else:
            x1, y1, x2, y2 = ax + aw, ay + ah / 2, bx - 3, by + bh / 2
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" marker-end="url(#sk-tip)"/>')
    for a, b in back:
        ax, ay, aw, ah, _ = pos[a]
        bx, by, bw, bh, _ = pos[b]
        if chain:
            x1, y1, x2, y2 = ax + aw / 2, ay + ah, bx + bw / 2, by + bh + 3
            d = f'M {x1:.1f} {y1:.1f} C {x1:.1f} {y1 + 24:.1f} {x2:.1f} {y2 + 24:.1f} {x2:.1f} {y2:.1f}'
        else:
            x1, y1, x2, y2 = ax + aw, ay + ah / 2, bx + bw + 3, by + bh / 2
            bulge = max(x1, x2) + 34
            d = f'M {x1:.1f} {y1:.1f} C {bulge:.1f} {y1:.1f} {bulge:.1f} {y2:.1f} {x2:.1f} {y2:.1f}'
        out.append(f'<path class="back" d="{d}" marker-end="url(#sk-tip)"/>')
    for i in range(n):
        x, y0, w, h, rows_ = pos[i]
        out.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h}" rx="7"/>')
        for j, r in enumerate(rows_):
            out.append(f'<text x="{x + w / 2:.1f}" y="{y0 + h / 2 + 14 * (j - (len(rows_) - 1) / 2):.1f}">{esc(r)}</text>')
    out.append('</svg>')
    return ''.join(out)

def grid_svg(rows):
    cell, pad = 92, 26
    n = len(rows)
    out = [f'<svg class="sketch grid" viewBox="0 0 {pad + cell * 4 + 6} {cell * n + pad}" role="img" aria-label="Wumpus world grid">']
    for r, row in enumerate(rows):
        y = cell * r + 4
        out.append(f'<text class="ax" x="12" y="{y + cell / 2:.0f}">{n - r}</text>')
        for c, txt in enumerate(row.split(';')):
            x = pad + cell * c
            toks = txt.replace(',', ' ').split()
            words = [t for t in txt.split(' ') if not re.match(r'^\d,\d$', t)]
            cls = 'pit' if any(t.startswith('P') for t in words) else 'wum' if any(t.startswith('W') for t in words) \
                else 'agent' if 'A' in words else 'safe' if 'OK' in words else 'gold' if 'G' in words else ''
            out.append(f'<rect class="cell {cls}" x="{x}" y="{y}" width="{cell - 4}" height="{cell - 4}" rx="6"/>')
            label = txt.replace('!', ' ✓')
            parts_ = textwrap.wrap(label, 9) or ['']
            for j, line in enumerate(parts_):
                out.append(f'<text x="{x + (cell - 4) / 2:.0f}" y="{y + (cell - 4) / 2 + 14 * (j - (len(parts_) - 1) / 2):.0f}">{esc(line)}</text>')
    for c in range(4):
        out.append(f'<text class="ax" x="{pad + cell * c + (cell - 4) / 2:.0f}" y="{cell * n + 18}">{c + 1}</text>')
    out.append('</svg>')
    return ''.join(out)

# ------------------------------------------------------------------ Act 2 breakdown from .study lines
def breakdown(code, tid, lines, has_sim):
    intuition = anchor = ''
    keys, comps = [], []
    i = 0
    while i < len(lines):
        line = lines[i]; i += 1
        if not line:
            continue
        kind, body = line.split('|', 1)
        if kind == 'I': intuition = body
        elif kind == 'M': anchor = body
        elif kind == 'B':
            h, d = body.split('|', 1)
            keys.append(f'<li><strong>{esc(h)}.</strong> {esc(d)}</li>')
        elif kind == 'X': comps.append(f'<p>{esc(body)}</p>')
        elif kind in ('D', 'G'):
            if has_sim:
                continue
            if kind == 'D':
                labels, cap = body.split('|', 1)
                comps.append(parts.diagram(labels.split('>'), caption=cap))
            else:
                labels, edges = body.split('|', 1)
                comps.append(parts.diagram(labels.split(';'), [tuple(map(int, v.split('>'))) for v in edges.split(',')]))
        elif kind == 'F':
            tex, fb = body.split('|', 1)
            comps.append(f'<div class="formula" title="{esc(fb, quote=True)}">{parts.formulas[tex]}</div>')
        elif kind == 'V':
            rows = []
            while i < len(lines) and lines[i].startswith('R|'):
                rows.append(lines[i][2:].split('|')); i += 1
            comps.append(parts.table(body.split('|'), rows, 'comparison'))
        elif kind == 'C':
            label, lang = body.split('|', 1)
            chunk = []
            while lines[i] != 'ENDCODE':
                chunk.append(lines[i]); i += 1
            i += 1
            comps.append(parts.codebox(label, lang, chunk))
        elif kind == 'W':
            comps.append('<h6>Line-by-line walkthrough</h6><ol class="walk">' + ''.join(f'<li>{esc(s)}</li>' for s in body.split('|')) + '</ol>')
    return intuition, keys, anchor, comps

# ------------------------------------------------------------------ Master answer sheet
def master_answer(code, ma, tex):
    out, table_head, table_rows, num = [], None, [], 0
    def flush():
        nonlocal table_head, table_rows
        if table_head:
            out.append(parts.table(table_head, table_rows, 'ma-table', trusted=True))
        table_head, table_rows = None, []
    for kind, body in ma['parts']:
        if kind != 'TR' and table_head:
            flush()
        if kind == 'DEF':
            out.append(f'<p class="ma-def"><span class="ma-step">Definition</span>{md(body)}</p>')
        elif kind == 'SKETCH':
            labels, edges, note = body.split('|', 2)
            edges = [tuple(map(int, e.split('>'))) for e in edges.split(',')]
            out.append(f'<figure class="ma-sketch"><p class="sk-note">✎ {md(note)}</p>{sketch_svg(labels.split(";"), edges)}'
                       '<figcaption>Exam sketch · redraw in under 90 seconds</figcaption></figure>')
        elif kind == 'GRID':
            *rows, note = body.split('|')
            out.append(f'<figure class="ma-sketch"><p class="sk-note">✎ {md(note)}</p>{grid_svg(rows)}'
                       '<figcaption>Exam sketch · 4 × 4 grid, [1,1] bottom-left</figcaption></figure>')
        elif kind == 'PT':
            m, head, text = body.split('|', 2)
            num += 1
            out.append(f'<div class="ma-pt"><span class="mk">[{m}M]</span><p><strong>{num}. {esc(head)}</strong> — {md(text)}</p></div>')
        elif kind == 'TT':
            out.append(f'<p class="ma-tt">{md(body)}</p>')
        elif kind == 'TH':
            table_head = body.split('|')
        elif kind == 'TR':
            table_rows.append([md(c) for c in body.split('|')])
        elif kind == 'CODE':
            label, lang, lines = body
            out.append(parts.codebox(label, lang, lines))
        elif kind == 'OUT':
            out.append(f'<p class="ma-out"><span>Expected output</span><code>{esc(body)}</code></p>')
        elif kind == 'FORMULA':
            t, fb = body.split('|', 1)
            out.append(f'<div class="formula" title="{esc(fb, quote=True)}">{tex[t]}</div>')
        elif kind == 'FIG':
            from ml_figs import figure
            fkind, spec, cap = body.split('|', 2)
            out.append(figure(fkind, spec, cap))
        elif kind == 'END':
            out.append(f'<p class="ma-end">{md(body)}</p>')
    flush()
    # tables built from md() cells must not be re-escaped
    twists = ''.join(f'<li>{md(t)}</li>' for t in ma['twists'])
    return (f'<div class="ma-sheet"><div class="ma-head"><span class="ma-badge">MASTER ANSWER · FULL MARKS TEMPLATE</span>'
            f'<span class="ma-target">Engineered for {ma["marks"]}M CIE · scale up below</span>'
            '<button type="button" class="ma-blur js-only" aria-pressed="false">Practice blind</button></div>'
            f'<p class="ma-q"><span>Q.</span>{esc(ma["q"])}</p><div class="ma-body">{"".join(out)}</div>'
            + (f'<div class="twist"><h6>If they twist the question…</h6><ul>{twists}</ul></div>' if twists else '') + '</div>')

def _table_trusted(head, rows, cls):
    return parts.table(head, rows, cls, trusted=True)

def latest_badges(pyqs):
    tags = []
    for src, *_ in pyqs:
        m = re.match(r'([^·]+)·\s*([^·]+)', src)
        if m:
            when, kind = m[1].strip(), m[2].strip().split(' ')[0]
            tag = f'{when} {kind}'.replace('22 Dec', 'Dec').replace('Jan 2026 SEE', 'Jan 2026 SEE')
            if tag not in tags:
                tags.append(tag)
    return tags[:2]

def stars_txt(n):
    return '★' * n + '☆' * (3 - n)

def act_topic(code, title, tid, lines, info, tex):
    has_sim = bool(info['sim'])
    intuition, keys, anchor, comps = breakdown(code, tid, lines, has_sim)
    pills = [f'<span class="pill star s{info["stars"]}">{stars_txt(info["stars"])}</span>',
             f'<span class="pill asked">Asked {len(info["pyq"])}×</span>']
    pills += [f'<span class="pill when">{esc(b)}</span>' for b in latest_badges(info['pyq'])]
    pills.append(f'<span class="pill weight">{esc(info["weight"])}</span>')
    pills += [f'<span class="pill qtype">{esc(t)}</span>' for t in info['types']]
    arch = ''.join(f'<li><span class="arch-k">Type {esc(k)}</span><span class="arch-t">{esc(t)}</span><span class="mk">{esc(m)}</span></li>' for k, t, m in info['arch'])
    pyq = ''.join(f'<li><span class="src">{esc(s)}</span><q>{esc(q)}</q>{f"<span class=mk>{esc(m)}</span>" if m else ""}</li>' for s, m, q in info['pyq'])
    sim = sim_html(info['sim'], code) if has_sim else ''
    mas = ''.join(master_answer(code, m, tex) for m in info['mas'])
    return (f'<article class="topic act-topic" id="t-{code.lower()}-{tid}" data-stars="{info["stars"]}" data-tid="{tid}">'
            f'<header class="topic-head"><div class="pill-row">{"".join(pills)}</div><h4>{esc(title)}</h4>'
            f'<label class="master-check js-only"><input type="checkbox" data-master="{code}:{tid}"><span>I can write this cold</span></label></header>'
            f'<section class="act act1"><h5 class="act-h"><span class="act-no">ACT 1</span>Question Radar <em>— what do they ask?</em></h5>'
            f'<ol class="archetypes">{arch}</ol>'
            f'<details class="pyq-strip" open><summary>Seen in real papers as · {len(info["pyq"])} sittings</summary><ul>{pyq}</ul></details></section>'
            f'<section class="act act2"><h5 class="act-h"><span class="act-no">ACT 2</span>Zero-to-Hero <em>— actually understand it</em></h5>'
            f'<div class="vibe"><span class="vibe-k">THE VIBE</span><p>{esc(intuition)}</p></div>{sim}'
            f'<div class="breakdown"><h6>Clear conceptual breakdown</h6><ul class="keys">{"".join(keys)}</ul>{"".join(comps)}'
            f'<p class="anchor"><strong>Memory anchor</strong>{esc(anchor)}</p></div>'
            f'<aside class="trap"><span class="trap-k">⚠ EXAMINER TRAP</span><p>{md(info["trap"])}</p></aside></section>'
            f'<section class="act act3"><h5 class="act-h"><span class="act-no">ACT 3</span>Master Answer <em>— write it literally like this</em></h5>{mas}</section>'
            '</article>')

def classic_topic(code, title, tid, lines, stars):
    html = parts.build_topic(code, title, tid, lines)
    head = (f'<div class="pill-row"><span class="pill star s{stars}">{stars_txt(stars)}</span></div>')
    html = html.replace('<article class="topic"', f'<article class="topic classic-topic" data-stars="{stars}" data-tid="{tid}"', 1)
    html = html.replace('<div class="topic-start">', f'<div class="topic-start">{head}', 1)
    html = html.replace('</h4>', f'</h4><label class="master-check js-only"><input type="checkbox" data-master="{code}:{tid}"><span>I can write this cold</span></label>', 1)
    return html

def star_map(code, acts):
    if acts:
        return {tid: t['stars'] for tid, t in acts['topics'].items()}
    m = {}
    for kind, c, title, note, tid in clusters:
        if c == code:
            m[tid] = 3 if kind == 'REPEAT' else max(m.get(tid, 2), 2)
    return m

def unit_panel(code, n, acts, stars):
    title, outcome, records = units[code, n]
    out = []
    for t, tid, lines in records:
        s = stars.get(tid, 1)
        if acts and tid in acts['topics']:
            out.append(act_topic(code, t, tid, lines, acts['topics'][tid], acts['tex']))
        else:
            out.append(classic_topic(code, t, tid, lines, s))
    index = ''.join(f'<a href="#t-{code.lower()}-{tid}"><span class="ix-star">{stars_txt(stars.get(tid, 1))}</span>{esc(t)}</a>' for t, tid, _ in records)
    return (f'<section class="unit u{n}" id="{code.lower()}-u{n}">'
            f'<header class="unit-title"><span class="pill">{code} · UNIT {n}</span><h3>{esc(title)}</h3><p>{esc(outcome)}</p>'
            f'<nav class="topic-index" aria-label="{code} Unit {n} topics">{index}</nav></header>{"".join(out)}</section>')

# ------------------------------------------------------------------ Battle plan
DEFAULT_PLAN = [('0–3 min', 'Choose your questions', 'Read every option. Tick the ones whose diagram or formula you can start immediately.'),
                ('3–28 min', 'First full question', 'Definition → diagram → mark-tagged points → example. Move on when the marks are covered.'),
                ('28–53 min', 'Second full question', 'Same rhythm. Write setup lines for code and formulas before substituting values.'),
                ('53–60 min', 'Mark-hunting sweep', 'Underline keywords, label diagrams, add one example line to any bare point.')]

def battle_plan(code, acts, stars, drills):
    name, desc, pages, cie, see, first, cuts_text = courses[code]
    rank = {3: [], 2: [], 1: []}
    for (c, n), (ut, _, records) in sorted(units.items()):
        if c != code:
            continue
        for t, tid, _ in records:
            rank[stars.get(tid, 1)].append((n, t, tid))
    def items(lst):
        return ''.join(f'<li><a href="#t-{code.lower()}-{tid}"><span class="u">U{n}</span>{esc(t)}</a></li>' for n, t, tid in lst) or '<li class="none">—</li>'
    bonus = ''
    if acts and acts['bonus']:
        bonus = ''.join(f'<li><a href="#t-{code.lower()}-{tid}">{md(text)}</a></li>' for text, tid in acts['bonus'])
    hit = (f'<div class="hit-list"><div class="hit h3"><h4>★★★ Learn tonight</h4><ol>{items(rank[3])}</ol></div>'
           f'<div class="hit h2"><h4>★★ Learn tomorrow</h4><ol>{items(rank[2])}</ol></div>'
           f'<div class="hit h1"><h4>★ Bonus / filler</h4><ol>{items(rank[1])}{bonus}</ol></div></div>')
    plan = [tuple(p) for p in acts['plan']] if acts and acts['plan'] else DEFAULT_PLAN
    plan_html = ''.join(f'<li><span class="phase-time">{esc(t)}</span><strong>{esc(a)}</strong><p>{esc(b)}</p></li>' for t, a, b in plan)
    if acts and acts['cold']:
        cold = acts['cold']
    else:
        cold = []
        for (c, n), (_, _, records) in sorted(units.items()):
            if c == code:
                for t, tid, lines in records:
                    if stars.get(tid, 1) == 3 or len(cold) < 6:
                        anchor = next((l[2:] for l in lines if l.startswith('M|')), '')
                        cold.append(f'{t}: {anchor}')
    cold_html = ''.join(f'<li><label><input type="checkbox" data-cold="{code}:{i}"><span>{md(c)}</span></label></li>' for i, c in enumerate(cold))
    cl = [(note, tid, title, kind) for kind, c, title, note, tid in clusters if c == code]
    cl_html = ''.join(f'<li><span class="pill {"hot" if k == "REPEAT" else ""}">{"🔥 High-yield" if k == "REPEAT" else "Syllabus priority"}</span>'
                      f'<a href="#t-{code.lower()}-{tid}">{esc(title)}</a><p>{esc(note)}</p></li>' for note, tid, title, k in cl)
    bank_html = ''
    if acts and acts['bank']:
        blocks = []
        for b in acts['bank']:
            inner = []
            for kind, body in b['parts']:
                if kind == 'BQ': inner.append(f'<p class="bq">{md(body)}</p>')
                elif kind == 'BNOTE': inner.append(f'<p class="bnote">{md(body)}</p>')
                else:
                    label, lang, lines = body
                    inner.append(parts.codebox(label, lang, lines))
            blocks.append(f'<details class="bank-item"><summary><span class="mk">{esc(b["marks"])}</span><strong>{esc(b["title"])}</strong>'
                          f'<span class="src">{esc(b["src"])}</span></summary><div class="bank-body">{"".join(inner)}</div></details>')
        bank_html = ('<section class="plan-block"><h3>PYQ write-it-yourself bank</h3>'
                     '<p class="muted">Real paper coding / SQL questions. Attempt on paper first, then open the full commented solution.</p>'
                     + ''.join(blocks) + '</section>')
    pattern = esc(acts['pattern']) if acts and acts['pattern'] else esc(cie)
    return (f'<div class="plan-grid"><section class="plan-block pattern-card"><h3>Your CIE II paper</h3><p>{pattern}</p>'
            f'<dl><dt>SEE scheme</dt><dd>{esc(see)}</dd><dt>Start with</dt><dd>{esc(first)}</dd><dt>Scope note</dt><dd>{esc(cuts_text)}</dd></dl></section>'
            f'<section class="plan-block"><h3>Your 60 minutes in the hall</h3><ol class="timeline hall">{plan_html}</ol></section></div>'
            f'<section class="plan-block"><h3>CIE II priority hit list</h3>{hit}</section>'
            f'<div class="plan-grid"><section class="plan-block"><h3>Night-before cold-recall checklist</h3>'
            f'<p class="muted">Say or scribble each one without looking. Tick only when it comes out clean.</p><ul class="cold">{cold_html}</ul></section>'
            f'<section class="plan-block"><h3>Question clusters from real papers</h3><ul class="clusters">{cl_html}</ul></section></div>'
            + bank_html)

# ------------------------------------------------------------------ Cheat sheet + drills
def cheat_panel(code, sheet, drills, acts):
    title, points, labels = sheet[code]
    entries = ''.join(f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k, v in points)
    anchors = []
    for (c, n), (_, _, records) in sorted(units.items()):
        if c == code:
            for t, tid, lines in records:
                anchor = next((l[2:] for l in lines if l.startswith('M|')), '')
                anchors.append(f'<li><span class="u">U{n}</span><strong>{esc(t)}</strong><span>{esc(anchor)}</span></li>')
    traps = ''
    if acts:
        traps = ''.join(f'<li><strong>{esc(positions[tid][1])}</strong> — {md(t["trap"])}</li>' for tid, t in acts['topics'].items() if t['trap'])
        traps = f'<section class="sheet-block traps"><h3>Trap list (read twice)</h3><ul>{traps}</ul></section>'
    drill_items = []
    for k, (kind, q, a, tid) in enumerate(drills[code], 1):
        sol = answer(f'<p>{esc(a)}</p>{linked_topic(tid, "Review the lesson")}', f'{code} drill {k} answer')
        drill_items.append(f'<article class="drill"><span class="pill">{k:02} · {esc(kind)}</span><h4>{esc(q)}</h4>{sol}</article>')
    return (f'<div class="sheet-grid"><section class="sheet-block"><h3>{esc(title)} · one page</h3><dl>{entries}</dl>{parts.diagram(labels, small=True)}</section>'
            f'<section class="sheet-block"><h3>Every topic in one line</h3><ul class="anchors">{"".join(anchors)}</ul></section></div>{traps}'
            f'<section class="sheet-block"><h3>Rapid-fire recall</h3><div class="drill-grid">{"".join(drill_items)}</div></section>')

# ------------------------------------------------------------------ Flashcards
def deck(code, acts, drills):
    cards = []
    if acts and acts['cards']:
        for front, back, tid in acts['cards']:
            cards.append(dict(f=md(front), b=md(back), t=positions[tid][1]))
    else:
        for kind, q, a, tid in drills[code]:
            cards.append(dict(f=esc(q), b=esc(a), t=positions[tid][1]))
        for (c, n), (_, _, records) in sorted(units.items()):
            if c == code:
                for t, tid, lines in records:
                    anchor = next((l[2:] for l in lines if l.startswith('M|')), '')
                    blue = [l.split('|') for l in lines if l.startswith('B|')]
                    cards.append(dict(f=f'Memory anchor · {esc(t)}?', b=esc(anchor), t=t))
                    if blue:
                        cards.append(dict(f=f'{esc(t)}: {esc(blue[0][1])}?', b=esc(blue[0][2]), t=t))
    return cards

def cards_panel(code, cards):
    data = json.dumps(cards, ensure_ascii=False).replace('</', '<' + chr(92) + '/')
    printable = ''.join(f'<li><p class="cf">{c["f"]}</p><p class="cb">{c["b"]}</p></li>' for c in cards)
    return (f'<div class="deck" data-deck="{code}"><div class="deck-bar js-only"><span class="deck-count"></span>'
            '<span class="deck-locked"></span><button type="button" class="control" data-deck-act="shuffle">Shuffle</button>'
            '<button type="button" class="control" data-deck-act="restart">Restart</button></div>'
            '<div class="card-stage js-only"><button type="button" class="flip-card" aria-live="polite"><span class="face front"></span><span class="face back"></span></button></div>'
            '<div class="deck-actions js-only"><button type="button" class="control" data-deck-act="prev">← Prev</button>'
            '<button type="button" class="control fuzzy" data-deck-act="fuzzy">Still fuzzy</button>'
            '<button type="button" class="control locked" data-deck-act="lock">Locked in ✓</button>'
            '<button type="button" class="control" data-deck-act="next">Next →</button></div>'
            '<p class="deck-help js-only">Space = flip · ← / → = previous / next · F = still fuzzy · L = locked in</p>'
            f'<ol class="card-print">{printable}</ol><script type="application/json" class="deck-data">{data}</script></div>')

# ------------------------------------------------------------------ Interactive mocks
def mock_paper(code, letter, content, interactive=True):
    mc, groups = content
    pid = f'mock-{letter.lower()}-{code.lower()}'
    full = 12 if mc else 15
    q_html, key_html = [], []
    if mc:
        q_html.append('<div class="question part-a"><h5>Part A · 6 MCQs · 1 mark each</h5><ol>')
        for i, (q, why, options, correct) in enumerate(mc, 1):
            opts = ''.join(f'<button type="button" class="mcq-opt" data-ok="{int(a == correct)}"><b>{a}.</b> {esc(o)}</button>' for a, o in zip('ABCD', options))
            q_html.append(f'<li class="mcq" data-q="{i}"><p>{esc(q)}</p><div class="mc-options">{opts}</div>'
                          f'<p class="mcq-why" hidden><strong>Answer {correct}.</strong> {esc(why)}</p></li>')
        q_html.append('</ol></div><h5 class="partb">Part B · answer any two full questions (12M each)</h5>')
    for n, group in enumerate(groups, 1):
        q_html.append(f'<div class="question"><h5>Question {n} · {full} marks</h5><ol type="a">')
        key_html.append(f'<div class="key-q" data-group="{n}"><h5>Question {n} <span class="gscore"></span></h5>')
        for i, (m, q, rubric) in enumerate(group):
            label = f'{n}{chr(97 + i)}'
            q_html.append(f'<li>{esc(q)} <span class="qmark">[{m}M]</span></li>')
            checks = ''.join(f'<li><label><input type="checkbox" data-m="{pm}" data-group="{n}"><span><strong>[{pm}M]</strong> {esc(d)}</span></label></li>' for pm, d in rubric)
            key_html.append(f'<p class="key-label">{label} · {m} marks</p><ul class="rubric checklist">{checks}</ul>')
        q_html.append('</ol></div>')
        key_html.append('</div>')
    return (f'<article class="paper" id="{pid}" data-mcq="{len(mc)}"><header class="paper-head">'
            f'<h4>{code} · Mock {letter} · {"Core patterns" if letter == "A" else "Transfer and troubleshooting"}</h4>'
            f'<p><strong>30 marks · 60 minutes</strong> · answer {"all six MCQs and " if mc else ""}any two full questions.</p>'
            '<div class="timer js-only" data-secs="3600"><span class="clock">60:00</span>'
            '<button type="button" class="control" data-timer="start">Start 60-min timer</button>'
            '<button type="button" class="control" data-timer="reset">Reset</button></div></header>'
            f'<div class="paper-questions">{"".join(q_html)}</div>'
            f'<details class="answer-key"><summary>Open marking scheme &amp; score yourself</summary>'
            '<p class="muted">Tick every rubric point your written answer actually contains. Only your best two questions count.</p>'
            f'{"".join(key_html)}<div class="score-bar"><span>Your score</span><strong class="score">0 / 30</strong>'
            '<span class="target">target 27 / 30</span><span class="meter"><i></i></span></div></details></article>')

def mocks_panel(code, mocks):
    return ''.join(mock_paper(code, L, mocks[code, L]) for L in 'AB')

# ------------------------------------------------------------------ subject workspace
TABS = [('plan', 'Battle Plan & Hit List'), ('u3', 'Unit 3'), ('u4', 'Unit 4'), ('u5', 'Unit 5'),
        ('cheat', '1-Page Cheat Sheet'), ('cards', 'Flashcards'), ('mocks', 'Timed Mocks')]

def subject_parts(code, sheet, drills, mocks):
    acts = read_acts(code)
    stars = star_map(code, acts)
    panels = {'plan': battle_plan(code, acts, stars, drills)}
    for n in (3, 4, 5):
        panels[f'u{n}'] = unit_panel(code, n, acts, stars)
    panels['cheat'] = cheat_panel(code, sheet, drills, acts)
    cards = deck(code, acts, drills)
    panels['cards'] = cards_panel(code, cards)
    panels['mocks'] = mocks_panel(code, mocks)
    topics = [tid for (c, n), (_, _, rec) in sorted(units.items()) if c == code for _, tid, _ in rec]
    must = [t for t in topics if stars.get(t, 1) == 3]
    return dict(acts=acts, stars=stars, panels=panels, topics=topics, must=must, cards=len(cards))

def subject_section(code, sp):
    name, desc, *_ = courses[code]
    accent, wash = ACCENTS[code]
    animated = sp['acts'] is not None
    tabs = ''.join(f'<button type="button" role="tab" class="tab" data-tab="{k}" aria-selected="false">{esc(v)}</button>' for k, v in TABS)
    panels = ''.join(f'<section class="panel" data-panel="{k}" role="tabpanel" aria-label="{esc(v)}"><h2 class="panel-title">{esc(v)}</h2>{sp["panels"][k]}</section>' for k, v in TABS)
    badge = '<span class="pill live">ANIMATED 3-ACT EDITION</span>' if animated else '<span class="pill">CLASSIC EDITION · animation coming</span>'
    return (f'<section class="subject" id="subject-{code.lower()}" data-code="{code}" data-total="{len(sp["topics"])}" '
            f'data-must=\'{json.dumps(sp["must"])}\' style="--accent:{accent};--wash:{wash};--subject:{accent}" hidden>'
            f'<header class="subject-head"><div class="sh-text"><div class="pill-row"><span class="pill code">{code}</span>{badge}</div>'
            f'<h2>{esc(name)}</h2><p>{esc(desc)}</p></div>'
            f'<div class="readiness"><div class="ring" data-ring="{code}"><svg viewBox="0 0 42 42"><circle class="track" cx="21" cy="21" r="17"/><circle class="fill" cx="21" cy="21" r="17"/></svg><span>0%</span></div>'
            f'<div><strong>Exam readiness</strong><p class="ready-text">0 of {len(sp["topics"])} topics locked</p><div class="bar"><i></i></div></div></div></header>'
            f'<a class="lm-banner lm-link" href="pdfs/{LASTMIN_NAMES[code]}" download data-code="{code}"><span class="bolt">⚡</span><span><strong>Exam in a few hours?</strong> '
            f'Download the Last-Minute PDF — only the most-asked questions with model answers to learn by heart.</span><span class="go">Download</span></a>'
            + (f'<a class="lm-banner" href="pdfs/{WORKBOOK_NAMES[code]}" download><span class="bolt">✎</span><span><strong>Numericals workbook.</strong> '
               'Step recipes, worked examples and past-paper practice with answers for every calculation.</span><span class="go">Download</span></a>' if code in WORKBOOK_NAMES else '')
            + 
            f'<aside class="assurance"><strong>Breathe. Everything is here.</strong> Every 2024-syllabus topic for Units 3–5, every past-paper question pattern '
            f'and a full-marks answer for each topic. Close every other tab. Start with the ★★★ list.</aside>'
            f'<nav class="tabs" role="tablist" aria-label="{code} sections">{tabs}<span class="tab-ink" aria-hidden="true"></span></nav>'
            f'{panels}</section>')

def home_card(code, sp):
    name, desc, *_ = courses[code]
    accent, wash = ACCENTS[code]
    animated = sp['acts'] is not None
    return (f'<article class="subject-card" style="--accent:{accent};--wash:{wash}" data-code="{code}">'
            f'<div class="sc-top"><span class="code">{code}</span>{"<span class=live-dot>ANIMATED</span>" if animated else ""}</div>'
            f'<div class="sc-mid"><div class="ring" data-ring="{code}"><svg viewBox="0 0 42 42"><circle class="track" cx="21" cy="21" r="17"/><circle class="fill" cx="21" cy="21" r="17"/></svg><span>0%</span></div>'
            f'<div><h3>{esc(name)}</h3><p>{esc(desc)}</p></div></div>'
            f'<p class="sc-must"><span class="must-left" data-must-left="{code}">{len(sp["must"])}</span> ★★★ must-know topics left · {len(sp["topics"])} topics · {sp["cards"]} flashcards</p>'
            f'<div class="sc-actions"><a class="btn primary" href="#/{code}/plan">Open study guide</a>'
            f'<a class="btn pdf-link" href="pdfs/{PDF_NAMES[code]}" download data-code="{code}">Full guide PDF</a></div>'
            f'<a class="btn quick lm-link" href="pdfs/{LASTMIN_NAMES[code]}" download data-code="{code}">⚡ Last-minute PDF · most-asked Qs</a>'
            + (f'<a class="btn quick" href="pdfs/{WORKBOOK_NAMES[code]}" download>✎ Numericals workbook PDF · recipes + practice</a>' if code in WORKBOOK_NAMES else '')
            + '</article>')

# ------------------------------------------------------------------ print edition (one subject)
def print_document(code, sp, css):
    name, desc, *_ = courses[code]
    accent, wash = ACCENTS[code]
    body = []
    for k, v in TABS:
        body.append(f'<section class="panel print-panel" data-panel="{k}"><h2 class="panel-title">{esc(v)}</h2>{sp["panels"][k]}</section>')
    cover = (f'<header class="print-cover"><p class="edition">RAMAIAH INSTITUTE OF TECHNOLOGY · SEMESTER 5 · CIE II · UNITS 3–5</p>'
             f'<h1>{code}<em>{esc(name)}</em></h1><p class="lede">{esc(desc)}</p>'
             '<p class="assurance"><strong>How to use this edition.</strong> Each topic runs in three acts: '
             '<b>Question Radar</b> (what is asked) → <b>Explanation</b> (understand it) → <b>Master Answer</b> (write it like this). '
             'Start with the ★★★ hit list on the next page.</p></header>')
    body = [re.sub(r'<details(?=[ >])', '<details open', b) for b in body]
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<title>{code} · {esc(name)} · CIE II Guide</title><style>{css}</style></head>'
            f'<body class="print-doc" style="--accent:{accent};--wash:{wash};--subject:{accent}"><main class="print-main">{cover}{"".join(body)}</main></body></html>')
