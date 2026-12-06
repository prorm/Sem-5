"""Exam-style SVG figures for CI53 Machine Learning: dendrograms, scatter plots, DBSCAN, elbow and ROC curves.

Every figure is plain SVG (no JS) so it prints crisply in the PDFs and works offline in the web app.
Spec strings are used by the .last files:  FIG|kind|spec|caption
"""
from html import escape as esc
import math

INK, MUTED, GRID = '#1C1917', '#78716C', '#E7E5E4'
PAL = ['#1D4ED8', '#EA580C', '#059669', '#9333EA', '#B91C1C']
NOISE = '#A8A29E'
FONT = 'font-family="DM Sans Study, DM Sans, Helvetica, Arial, sans-serif"'


def _nice(lo, hi, n=5):
    span = hi - lo or 1
    step = 10 ** math.floor(math.log10(span / n))
    for m in (1, 2, 2.5, 5, 10):
        if span / (step * m) <= n:
            step *= m
            break
    start = math.floor(lo / step) * step
    ticks, t = [], start
    while True:
        ticks.append(round(t, 6))
        if t >= hi - 1e-9:
            break
        t += step
    return ticks


def _fmt(v):
    return f'{v:g}' if abs(v - round(v)) > 1e-9 else str(int(round(v)))


def _svg(w, h, body, label):
    return (f'<svg class="mlfig" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label, quote=True)}" {FONT} '
            f'style="max-width:100%;height:auto">{body}</svg>')


# ------------------------------------------------------------------ dendrogram
def dendrogram(leaves, merges, cut=None, axis='Merge distance', title=''):
    """leaves: list of names. merges: list of (left_members, right_members, height) in merge order.
    Members are strings of leaf names joined by '' (single letters) or tuples."""
    def key(m):
        return frozenset(m if isinstance(m, (tuple, list)) else list(m))
    children = {}
    for a, b, h in merges:
        children[key(a) | key(b)] = (key(a), key(b), h)
    root = max(children, key=len) if children else frozenset(leaves)
    order = []
    def walk(node):
        if node in children:
            a, b, _ = children[node]
            walk(a); walk(b)
        else:
            order.extend(sorted(node, key=leaves.index))
    walk(root)
    W, H, L, R, T, B = 520, 250, 58, 20, 22, 40
    hmax = max(h for _, _, h in merges) * 1.12
    ys = lambda h: T + (H - T - B) * (1 - h / hmax)
    xs = {frozenset([n]): L + 20 + i * (W - L - R - 40) / max(1, len(order) - 1) for i, n in enumerate(order)}
    yv = {frozenset([n]): ys(0) for n in order}
    out = [f'<line x1="{L}" y1="{T-6}" x2="{L}" y2="{ys(0)}" stroke="{INK}" stroke-width="1.2"/>']
    ticks = sorted({round(h, 3) for _, _, h in merges})
    for t in ticks:
        y = ys(t)
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="{GRID}" stroke-dasharray="3 3"/>'
                   f'<line x1="{L-4}" y1="{y:.1f}" x2="{L}" y2="{y:.1f}" stroke="{INK}"/>'
                   f'<text x="{L-7}" y="{y+3.5:.1f}" font-size="10.5" text-anchor="end" fill="{INK}">{_fmt(t)}</text>')
    out.append(f'<text x="14" y="{(T+ys(0))/2:.0f}" font-size="10" fill="{MUTED}" transform="rotate(-90 14 {(T+ys(0))/2:.0f})" text-anchor="middle">{esc(axis)}</text>')
    for i, (a, b, h) in enumerate(merges):
        ka, kb = key(a), key(b)
        xa, xb, y = xs[ka], xs[kb], ys(h)
        col = PAL[0]
        out.append(f'<path d="M{xa:.1f} {yv[ka]:.1f} V{y:.1f} H{xb:.1f} V{yv[kb]:.1f}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linejoin="round"/>')
        out.append(f'<circle cx="{(xa+xb)/2:.1f}" cy="{y:.1f}" r="8" fill="#fff" stroke="{col}" stroke-width="1.2"/>'
                   f'<text x="{(xa+xb)/2:.1f}" y="{y+3.5:.1f}" font-size="9" font-weight="700" text-anchor="middle" fill="{col}">{i+1}</text>')
        xs[ka | kb] = (xa + xb) / 2
        yv[ka | kb] = y
    for n in order:
        x = xs[frozenset([n])]
        out.append(f'<text x="{x:.1f}" y="{ys(0)+16:.1f}" font-size="12" font-weight="700" text-anchor="middle" fill="{INK}">{esc(n)}</text>')
    if cut is not None:
        y = ys(cut)
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="#B91C1C" stroke-width="1.6" stroke-dasharray="7 4"/>'
                   f'<text x="{W-R}" y="{y-5:.1f}" font-size="10" text-anchor="end" fill="#B91C1C" font-weight="700">cut at {_fmt(cut)}</text>')
    if title:
        out.append(f'<text x="{W/2}" y="13" font-size="11" text-anchor="middle" fill="{MUTED}" font-weight="700">{esc(title)}</text>')
    return _svg(W, H, ''.join(out), f'Dendrogram of {", ".join(leaves)}')


# ------------------------------------------------------------------ scatter (K-means, DBSCAN 2-D)
def scatter(points, centroids=(), circles=(), links=False, xlab='x', ylab='y', moved=(), title=''):
    """points: (name, x, y, group) with group int or 'noise'; centroids: (name, x, y, group);
    circles: (x, y, r, group); moved: (x0,y0,x1,y1,group) arrows for centroid moves."""
    allx = [p[1] for p in points] + [c[1] for c in centroids] + [c[0] - c[2] for c in circles] + [c[0] + c[2] for c in circles]
    ally = [p[2] for p in points] + [c[2] for c in centroids] + [c[1] - c[2] for c in circles] + [c[1] + c[2] for c in circles]
    xt, yt = _nice(min(allx) - .5, max(allx) + .5), _nice(min(ally) - .5, max(ally) + .5)
    x0, x1, y0, y1 = xt[0], xt[-1], yt[0], yt[-1]
    W, L, R, T, B = 460, 44, 16, 18, 34
    pw = W - L - R
    ph = min(230, pw * (y1 - y0) / (x1 - x0)) if x1 > x0 else 200
    ph = max(140, ph)
    H = T + ph + B
    X = lambda v: L + (v - x0) / (x1 - x0) * pw
    Y = lambda v: T + ph - (v - y0) / (y1 - y0) * ph
    col = lambda g: NOISE if g == 'noise' else PAL[int(g) % len(PAL)]
    out = [f'<rect x="{L}" y="{T}" width="{pw}" height="{ph:.1f}" fill="#FAFAF9" stroke="{GRID}"/>']
    for t in xt:
        out.append(f'<line x1="{X(t):.1f}" y1="{T}" x2="{X(t):.1f}" y2="{T+ph:.1f}" stroke="{GRID}"/>'
                   f'<text x="{X(t):.1f}" y="{T+ph+13:.1f}" font-size="9.5" text-anchor="middle" fill="{MUTED}">{_fmt(t)}</text>')
    for t in yt:
        out.append(f'<line x1="{L}" y1="{Y(t):.1f}" x2="{L+pw}" y2="{Y(t):.1f}" stroke="{GRID}"/>'
                   f'<text x="{L-5}" y="{Y(t)+3:.1f}" font-size="9.5" text-anchor="end" fill="{MUTED}">{_fmt(t)}</text>')
    out.append(f'<text x="{L+pw/2}" y="{H-4}" font-size="10" text-anchor="middle" fill="{MUTED}">{esc(xlab)}</text>'
               f'<text x="11" y="{T+ph/2:.0f}" font-size="10" text-anchor="middle" fill="{MUTED}" transform="rotate(-90 11 {T+ph/2:.0f})">{esc(ylab)}</text>')
    sx = pw / (x1 - x0)
    for cx, cy, r, g in circles:
        out.append(f'<ellipse cx="{X(cx):.1f}" cy="{Y(cy):.1f}" rx="{r*sx:.1f}" ry="{r*ph/(y1-y0):.1f}" fill="{col(g)}" fill-opacity=".07" stroke="{col(g)}" stroke-dasharray="4 3"/>')
    if links:
        cmap = {c[3]: c for c in centroids}
        for n, x, y, g in points:
            if g in cmap:
                out.append(f'<line x1="{X(x):.1f}" y1="{Y(y):.1f}" x2="{X(cmap[g][1]):.1f}" y2="{Y(cmap[g][2]):.1f}" stroke="{col(g)}" stroke-opacity=".45" stroke-width="1.1"/>')
    for xa, ya, xb, yb, g in moved:
        out.append(f'<defs><marker id="mv{g}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 10 5 0 10z" fill="{col(g)}"/></marker></defs>'
                   f'<line x1="{X(xa):.1f}" y1="{Y(ya):.1f}" x2="{X(xb):.1f}" y2="{Y(yb):.1f}" stroke="{col(g)}" stroke-width="1.6" stroke-dasharray="3 2" marker-end="url(#mv{g})"/>')
    for n, x, y, g in points:
        shape = (f'<path d="M{X(x)-4:.1f} {Y(y)-4:.1f}l8 8m0 -8l-8 8" stroke="{NOISE}" stroke-width="2"/>' if g == 'noise'
                 else f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4.6" fill="{col(g)}" stroke="#fff" stroke-width="1"/>')
        out.append(shape + f'<text x="{X(x)+6:.1f}" y="{Y(y)-6:.1f}" font-size="10" font-weight="700" fill="{INK}">{esc(n)}</text>')
    for n, x, y, g in centroids:
        px, py = X(x), Y(y)
        out.append(f'<path d="M{px:.1f} {py-8:.1f} L{px+2.4:.1f} {py-2.5:.1f} L{px+8:.1f} {py-2.5:.1f} L{px+3.5:.1f} {py+1.5:.1f} '
                   f'L{px+5.2:.1f} {py+7.5:.1f} L{px:.1f} {py+4:.1f} L{px-5.2:.1f} {py+7.5:.1f} L{px-3.5:.1f} {py+1.5:.1f} '
                   f'L{px-8:.1f} {py-2.5:.1f} L{px-2.4:.1f} {py-2.5:.1f}Z" fill="#fff" stroke="{col(g)}" stroke-width="1.8"/>'
                   f'<text x="{px+9:.1f}" y="{py+12:.1f}" font-size="9.5" font-weight="700" fill="{col(g)}">{esc(n)}</text>')
    if title:
        out.append(f'<text x="{L+pw/2}" y="12" font-size="10.5" font-weight="700" text-anchor="middle" fill="{MUTED}">{esc(title)}</text>')
    return _svg(W, H, ''.join(out), title or 'Scatter plot')


# ------------------------------------------------------------------ 1-D number line (DBSCAN / 1-D K-means)
def numberline(points, eps=None, title=''):
    """points: (name, x, label) where label is 'core' 'border' 'noise' or an int cluster."""
    xs = [p[1] for p in points]
    lo, hi = min(xs) - (eps or 1), max(xs) + (eps or 1)
    W, L, R = 520, 24, 24
    X = lambda v: L + (v - lo) / (hi - lo) * (W - L - R)
    y = 70
    out = [f'<line x1="{L}" y1="{y}" x2="{W-R}" y2="{y}" stroke="{INK}" stroke-width="1.2"/>']
    for t in _nice(lo, hi, 12):
        if lo <= t <= hi:
            out.append(f'<line x1="{X(t):.1f}" y1="{y-3}" x2="{X(t):.1f}" y2="{y+3}" stroke="{INK}"/>'
                       f'<text x="{X(t):.1f}" y="{y+16}" font-size="9.5" text-anchor="middle" fill="{MUTED}">{_fmt(t)}</text>')
    style = {'core': (PAL[0], 'CORE'), 'border': (PAL[1], 'BORDER'), 'noise': (NOISE, 'NOISE')}
    for n, x, lab in points:
        c, word = style.get(lab, (PAL[int(lab) % len(PAL)] if isinstance(lab, int) else INK, ''))
        if eps and lab == 'core':
            out.append(f'<rect x="{X(x-eps):.1f}" y="{y-14}" width="{X(x+eps)-X(x-eps):.1f}" height="28" rx="14" fill="{c}" fill-opacity=".06" stroke="{c}" stroke-opacity=".45" stroke-dasharray="3 3"/>')
    for n, x, lab in points:
        c, word = style.get(lab, (PAL[int(lab) % len(PAL)] if isinstance(lab, int) else INK, ''))
        dot = (f'<path d="M{X(x)-5:.1f} {y-5}l10 10m0 -10l-10 10" stroke="{c}" stroke-width="2.2"/>' if lab == 'noise'
               else f'<circle cx="{X(x):.1f}" cy="{y}" r="6" fill="{c}" stroke="#fff" stroke-width="1.2"/>')
        out.append(dot + f'<text x="{X(x):.1f}" y="{y-22}" font-size="11" font-weight="700" text-anchor="middle" fill="{INK}">{esc(n)}</text>')
        if word:
            out.append(f'<text x="{X(x):.1f}" y="{y+31}" font-size="8.5" font-weight="700" text-anchor="middle" fill="{c}">{word}</text>')
    if eps:
        out.append(f'<text x="{W-R}" y="14" font-size="10" text-anchor="end" fill="{MUTED}">dashed band = ε-neighbourhood (ε = {_fmt(eps)}) around core points</text>')
    if title:
        out.append(f'<text x="{L}" y="14" font-size="10.5" font-weight="700" fill="{MUTED}">{esc(title)}</text>')
    return _svg(W, 112, ''.join(out), title or 'Number line')


# ------------------------------------------------------------------ line chart (elbow, ROC)
def curve(xs, ys, xlab, ylab, mark=None, diag=False, area=False, labels=None, title='', step=False, ylim=None):
    W, H, L, R, T, B = 440, 230, 48, 18, 20, 36
    xt = _nice(min(xs), max(xs), 6)
    yt = _nice(*(ylim or (min(0, min(ys)), max(ys))), 5)
    x0, x1, y0, y1 = xt[0], xt[-1], yt[0], yt[-1]
    X = lambda v: L + (v - x0) / (x1 - x0) * (W - L - R)
    Y = lambda v: T + (H - T - B) * (1 - (v - y0) / (y1 - y0))
    out = []
    for t in xt:
        out.append(f'<line x1="{X(t):.1f}" y1="{T}" x2="{X(t):.1f}" y2="{H-B}" stroke="{GRID}"/>'
                   f'<text x="{X(t):.1f}" y="{H-B+13}" font-size="9.5" text-anchor="middle" fill="{MUTED}">{_fmt(t)}</text>')
    for t in yt:
        out.append(f'<line x1="{L}" y1="{Y(t):.1f}" x2="{W-R}" y2="{Y(t):.1f}" stroke="{GRID}"/>'
                   f'<text x="{L-5}" y="{Y(t)+3:.1f}" font-size="9.5" text-anchor="end" fill="{MUTED}">{_fmt(t)}</text>')
    pts = list(zip(xs, ys))
    if step:
        path = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            path.append(b)
        pts_draw = path
    else:
        pts_draw = pts
    d = 'M' + ' L'.join(f'{X(a):.1f} {Y(b):.1f}' for a, b in pts_draw)
    if area:
        out.append(f'<path d="{d} L{X(pts_draw[-1][0]):.1f} {Y(y0):.1f} L{X(pts_draw[0][0]):.1f} {Y(y0):.1f}Z" fill="{PAL[0]}" fill-opacity=".12"/>')
    if diag:
        out.append(f'<line x1="{X(x0):.1f}" y1="{Y(y0):.1f}" x2="{X(x1):.1f}" y2="{Y(y1):.1f}" stroke="{NOISE}" stroke-dasharray="5 4"/>'
                   f'<text x="{X(x1)-4:.1f}" y="{Y(y1)+30:.1f}" font-size="9" text-anchor="end" fill="{MUTED}">random guess (AUC 0.5)</text>')
    out.append(f'<path d="{d}" fill="none" stroke="{PAL[0]}" stroke-width="2.4" stroke-linejoin="round"/>')
    for i, (a, b) in enumerate(pts):
        hot = mark is not None and abs(a - mark) < 1e-9
        out.append(f'<circle cx="{X(a):.1f}" cy="{Y(b):.1f}" r="{6 if hot else 3.6}" fill="{"#B91C1C" if hot else PAL[0]}" stroke="#fff" stroke-width="1.2"/>')
        if labels:
            out.append(f'<text x="{X(a)+6:.1f}" y="{Y(b)-7:.1f}" font-size="9.5" fill="{INK}">{esc(labels[i])}</text>')
    if mark is not None:
        mb = dict(pts)[mark]
        out.append(f'<text x="{X(mark)+10:.1f}" y="{Y(mb)-14:.1f}" font-size="10.5" font-weight="700" fill="#B91C1C">elbow → K = {_fmt(mark)}</text>')
    out.append(f'<text x="{(L+W-R)/2:.0f}" y="{H-4}" font-size="10" text-anchor="middle" fill="{MUTED}">{esc(xlab)}</text>'
               f'<text x="11" y="{(T+H-B)/2:.0f}" font-size="10" text-anchor="middle" fill="{MUTED}" transform="rotate(-90 11 {(T+H-B)/2:.0f})">{esc(ylab)}</text>')
    if title:
        out.append(f'<text x="{(L+W-R)/2:.0f}" y="12" font-size="10.5" font-weight="700" text-anchor="middle" fill="{MUTED}">{esc(title)}</text>')
    return _svg(W, H, ''.join(out), title or f'{ylab} against {xlab}')


# ------------------------------------------------------------------ spec parser for .last files
def from_spec(kind, spec):
    """Parse compact specs used in CI53.last  FIG|kind|spec|caption."""
    if kind == 'dendro':
        # leaves=A,B,C,D; merges=A+B@2/C+D@4/AB+CD@5; cut=4.5; title=...
        f = dict(p.split('=', 1) for p in spec.split(';'))
        leaves = f['leaves'].split(',')
        merges = []
        for m in f['merges'].split('/'):
            pair, h = m.split('@')
            a, b = pair.split('+')
            merges.append((tuple(a.split('.')) if '.' in a else a, tuple(b.split('.')) if '.' in b else b, float(h)))
        return dendrogram(leaves, merges, float(f['cut']) if 'cut' in f else None, f.get('axis', 'Merge distance'), f.get('title', ''))
    if kind == 'scatter':
        # pts=P1:1:2:0,P2:...; cen=C1:2:3:0,...; links=1; xlab=..; ylab=..; eps=1.5 (circles around core pts listed in core=P1,P2)
        f = dict(p.split('=', 1) for p in spec.split(';'))
        pts = []
        for p in f['pts'].split(','):
            n, x, y, g = p.split(':')
            pts.append((n, float(x), float(y), g if g == 'noise' else int(g)))
        cen = []
        for p in f.get('cen', '').split(','):
            if p:
                n, x, y, g = p.split(':')
                cen.append((n, float(x), float(y), int(g)))
        circles = []
        if 'eps' in f:
            core = f['core'].split(',')
            circles = [(x, y, float(f['eps']), g) for n, x, y, g in pts if n in core]
        moved = []
        for p in f.get('moved', '').split(','):
            if p:
                xa, ya, xb, yb, g = p.split(':')
                moved.append((float(xa), float(ya), float(xb), float(yb), int(g)))
        return scatter(pts, cen, circles, f.get('links') == '1', f.get('xlab', 'x'), f.get('ylab', 'y'), moved, f.get('title', ''))
    if kind == 'line':
        f = dict(p.split('=', 1) for p in spec.split(';'))
        pts = []
        for p in f['pts'].split(','):
            n, x, lab = p.split(':')
            pts.append((n, float(x), int(lab) if lab.isdigit() else lab))
        return numberline(pts, float(f['eps']) if 'eps' in f else None, f.get('title', ''))
    if kind == 'curve':
        f = dict(p.split('=', 1) for p in spec.split(';'))
        xs = [float(v) for v in f['x'].split(',')]
        ys = [float(v) for v in f['y'].split(',')]
        ylim = tuple(float(v) for v in f['ylim'].split(',')) if 'ylim' in f else None
        return curve(xs, ys, f.get('xlab', 'x'), f.get('ylab', 'y'), float(f['mark']) if 'mark' in f else None,
                     f.get('diag') == '1', f.get('area') == '1', f['labels'].split(',') if 'labels' in f else None,
                     f.get('title', ''), ylim=ylim)
    raise ValueError(kind)


def figure(kind, spec, caption):
    return (f'<figure class="ma-sketch ml-fig">{from_spec(kind, spec)}'
            f'<figcaption>{esc(caption)}</figcaption></figure>')
