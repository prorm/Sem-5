from collections import defaultdict
from html import escape as esc
from pathlib import Path
from base64 import b64encode
import json, re, subprocess, textwrap
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

work = Path(__file__).parent
dest = work.parent / 'Semester5_CIE2_Study_Guide.html'
codes = ('CI51', 'CI52', 'CI53', 'CI54', 'AL58', 'CIE554', 'CIAEC59')
courses = {}
clusters = []
units = {}
positions = {}
formulas = {}
answers = 0
graphics = 0
programs = 0

def read(name):
    return (work / name).read_text(encoding='utf-8-sig')

def capture_sources():
    for line in read('evidence.data').splitlines():
        if not line:
            continue
        kind, code, *fields = line.split('|')
        if kind == 'COURSE':
            courses[code] = fields
        else:
            assert kind in ('REPEAT', 'SCOPE')
            clusters.append((kind, code, *fields))
    for code in codes:
        for line in read(f'{code}.study').splitlines():
            if line.startswith('UNIT|'):
                _, course, n, title, objective = line.split('|', 4)
                assert code == course
                group = []
                units[code, int(n)] = (title, objective, group)
            elif line.startswith('T|'):
                _, title, tid = line.split('|', 2)
                record = []
                group.append((title, tid, record))
                assert tid not in positions
                positions[tid] = (code, title)
            else:
                record.append(line)
    assert len(units) == 3 * len(codes)
    tex = sorted({line.split('|', 2)[1] for unit in units.values()
                   for _, _, lines in unit[2] for line in lines if line.startswith('F|')})
    out = subprocess.run(['node', str(work/'render-math.cjs')], input=json.dumps(tex),
                         encoding='utf-8', capture_output=True, check=True)
    formulas.update(zip(tex, json.loads(out.stdout)))

def linked_topic(tid, label=None):
    course, title = positions[tid]
    return f'<a href="#t-{course.lower()}-{tid}">{esc(label or title)}</a>'

def svg_graph(labels, edges=None, small=False):
    global graphics
    graphics += 1
    sid = f'svg-{graphics}'
    count = len(labels)
    width = 438
    if edges is None:
        edges = [(i, i+1) for i in range(count-1)]
        cap = min(4 if small else 3,count)
        pos = {}
        for i in range(count):
            row,col=divmod(i,cap)
            if row%2:
                col=cap-1-col
            pos[i]=(width/cap*(col+.5),24+row*65, width/cap-18,35)
        height=50+65*((count-1)//cap)
    else:
        indegree = [0]*count
        for a,b in edges:
            indegree[b] += 1
        ready = [i for i in range(count) if indegree[i]==0]
        levels = []
        while ready:
            levels.append(ready)
            new=[]
            for a,b in edges:
                if a in ready:
                    indegree[b] -= 1
                    if indegree[b] == 0:
                        new.append(b)
            ready=sorted(new)
        assert sum(map(len,levels)) == count, labels
        if len(levels)>4 and edges==[(i,i+1) for i in range(count-1)]:
            return svg_graph(labels,small=small)
        nlevels=len(levels)
        height=max(57, max(map(len,levels))*48+4)
        boxw=min(139,width/nlevels-17)
        if nlevels>=5:
            height=max(height,80)
        pos={i:(width/nlevels*(level+.5),height/len(elems)*(j+.5),boxw,36)
             for level,elems in enumerate(levels) for j,i in enumerate(elems)}
    paths=[]
    for a,b in edges:
        ax,ay,aw,ah=pos[a]
        bx,by,bw,bh=pos[b]
        if ax==bx:
            sign=1 if by>ay else -1
            y1,y2=ay+sign*ah/2,by-sign*(bh/2+2)
            d=f'M {ax:.2f} {y1:.2f} V {y2:.2f}'
        else:
            sign=1 if bx>ax else -1
            x1,x2=ax+sign*aw/2,bx-sign*(bw/2+2)
            middle=(x1+x2)/2
            d=f'M {x1:.2f} {ay:.2f} H {middle:.2f} V {by:.2f} H {x2:.2f}'
        paths.append(f'<path class="edge" d="{d}" marker-end="url(#{sid}-tip)"/>')
    nodes=[]
    for i,label in enumerate(labels):
        x,y,w,h=pos[i]
        rows=textwrap.wrap(label,width=int(w/6.2),break_long_words=False,break_on_hyphens=False)
        nodes.append(f'<rect class="node" x="{x-w/2:.2f}" y="{y-h/2:.2f}" width="{w:.2f}" height="{h}" rx="8"/>')
        for j,row in enumerate(rows):
            nodes.append(f'<text x="{x:.2f}" y="{y+13*(j-(len(rows)-1)/2):.2f}">{esc(row)}</text>')
    title='; '.join(f'{labels[a]} to {labels[b]}' for a,b in edges)
    return (f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="{sid}-title">'
            f'<title id="{sid}-title">{esc(title)}</title>'
            f'<defs><marker id="{sid}-tip" viewBox="0 0 10 10" refX="8" refY="5" '
            'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            '<path d="M0 0 10 5 0 10z" fill="currentColor"/></marker></defs>'
            + ''.join(paths+nodes)+'</svg>')

def diagram(labels, edges=None, caption=None, small=False):
    suffix=f'<figcaption>{esc(caption)}</figcaption>' if caption else ''
    return f'<figure class="diagram">{svg_graph(labels,edges,small)}{suffix}</figure>'

def wumpus_grid():
    cells=[]
    for x,y,a,b,kind in [
        (1,3,'1,3','?','unknown'),(2,3,'2,3','?','unknown'),(3,3,'3,3','?','unknown'),
        (1,2,'1,2','No breeze','clear'),(2,2,'2,2','No pit','clear'),(3,2,'3,2','?','unknown'),
        (1,1,'1,1','No breeze','clear'),(2,1,'2,1','Breeze','clear'),(3,1,'3,1','Pit','pit')]:
        X,Y=40+(x-1)*122,12+(3-y)*52
        fill={'pit':'#fde4d3','clear':'#f0f6e9','unknown':'#faf8f5'}[kind]
        cells.append(f'<rect x="{X}" y="{Y}" width="118" height="48" rx="6" fill="{fill}" stroke="#cfb9ab"/>'
                     f'<text x="{X+59}" y="{Y+16}">{a}</text><text x="{X+59}" y="{Y+32}">{b}</text>')
    return ('<figure class="diagram"><svg viewBox="0 0 438 178" role="img" aria-label="Wumpus grid shows forced pit at 3,1">'
            +''.join(cells)+'</svg><figcaption>Start at the lower-left. Mark the observations before deducing the pit.</figcaption></figure>')

def table(head, rows, cls='', trusted=False):
    assert all(len(row)==len(head) for row in rows)
    header=''.join(f'<th scope="col">{esc(h)}</th>' for h in head)
    body=''.join('<tr>'+''.join(f'<td data-label="{esc(head[i],quote=True)}">{v if trusted else esc(v)}</td>'
                              for i,v in enumerate(row))+'</tr>' for row in rows)
    return f'<div class="table-wrap"><table class="{cls}"><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>'

def codebox(label, lang, source):
    global programs
    programs += 1
    key=f'code-{programs}'
    chunks=[]
    while len(source)>54:
        cut=max((i for i in range(25,51) if not source[i].strip()),default=49)
        chunks.append(source[:cut])
        source=source[cut:]
    chunks.append(source)
    result=[]
    for i,chunk in enumerate(chunks):
        snippet=highlight('\n'.join(chunk),get_lexer_by_name(lang),HtmlFormatter(nowrap=True))
        heading=label if len(chunks)==1 else f'{label} · Part {i+1} of {len(chunks)}'
        button=f'<button type="button" class="copy js-only" data-source="{key}">Copy code</button>' if i==0 else ''
        result.append(f'<div class="codebox"><div class="codebar"><span>{esc(heading)}</span>{button}</div><pre><code>{snippet}</code></pre></div>')
    return f'<div class="code-group" id="{key}">{"".join(result)}</div>'

def build_topic(code, title, tid, lines):
    intuition,anchor='',''
    blueprint=[]
    components=[]
    i=0
    while i<len(lines):
        line=lines[i]
        i+=1
        if not line:
            continue
        kind,body=line.split('|',1)
        if kind=='I':
            intuition=body
        elif kind=='B':
            heading,desc=body.split('|',1)
            blueprint.append(f'<li><span class="mark">[2M]</span><p><strong>{esc(heading)}.</strong> {esc(desc)}</p></li>')
        elif kind=='M':
            anchor=body
        elif kind=='X':
            components.append(f'<p>{esc(body)}</p>')
        elif kind=='D':
            labels,cap=body.split('|',1)
            components.append(diagram(labels.split('>'),caption=cap))
        elif kind=='G':
            if tid=='node':
                body='Client socket;Node HTTP;Event loop / V8;OS or worker pool;HTTP response|0>1,1>2,2>3,2>4'
            labels,edges=body.split('|',1)
            components.append(diagram(labels.split(';'),[tuple(map(int,v.split('>'))) for v in edges.split(',')]))
        elif kind=='F':
            tex,fallback=body.split('|',1)
            components.append(f'<div class="formula" data-tex="{esc(tex,quote=True)}" title="{esc(fallback,quote=True)}">{formulas[tex]}</div>')
        elif kind=='V':
            rows=[]
            while i<len(lines) and lines[i].startswith('R|'):
                rows.append(lines[i][2:].split('|'))
                i+=1
            components.append(table(body.split('|'),rows,'comparison'))
        elif kind=='C':
            label,lang=body.split('|',1)
            chunk=[]
            while lines[i]!='ENDCODE':
                chunk.append(lines[i])
                i+=1
            i+=1
            components.append(codebox(label,lang,chunk))
        elif kind=='W':
            steps=body.split('|')
            assert len(steps)==3,(tid,steps)
            components.append('<h5>How to explain the code</h5><ol class="walk">'+''.join(
                f'<li>{esc(step)}</li>' for step in steps)+'</ol>')
        else:
            raise ValueError(line)
    if tid=='wumpus':
        components.append(wumpus_grid())
    assert intuition and len(blueprint)==3 and anchor and components,title
    return (f'<article class="topic" id="t-{code.lower()}-{tid}"><div class="topic-start">'
            f'<h4>{esc(title)}</h4><p class="intuition">{esc(intuition)}</p></div>'
            '<div class="blueprint"><h5>6-mark answer blueprint</h5><ol>'+''.join(blueprint)+
            '</ol><p class="practice-mark"><strong>For 8 marks</strong> add a labelled diagram, a worked trace or a scenario result from the example below [2M].</p></div>'
            f'<p class="anchor"><strong>Memory anchor</strong>{esc(anchor)}</p>'
            '<div class="worked"><h5>Worked proof</h5>'+''.join(components)+'</div></article>')

def unit_section(code, n):
    title,outcome,records=units[code,n]
    pid=f'{code.lower()}-u{n}'
    nav=''.join(linked_topic(tid,title) for title,tid,_ in records)
    topics=''.join(build_topic(code,title,tid,lines) for title,tid,lines in records)
    return (f'<section class="unit u{n}" id="{pid}" aria-labelledby="{pid}-title">'
            f'<header class="unit-title"><div class="unit-topline"><span class="pill">{code} · UNIT {n}</span>'
            f'<label class="progress-toggle js-only"><input type="checkbox" data-progress="{pid}" '
            f'aria-label="Mark {code} Unit {n} complete">Mark complete</label></div>'
            f'<h3 id="{pid}-title">{esc(title)}</h3><p>{esc(outcome)}</p></header>'
            f'<nav class="topic-index" aria-label="{code} Unit {n} topics">{nav}</nav>{topics}</section>')

def answer(inner, label):
    global answers
    answers+=1
    return (f'<div class="answer" data-open="true"><div class="answer-content" id="answer-{answers}">{inner}</div>'
            f'<button class="reveal-btn" type="button" aria-expanded="true" aria-controls="answer-{answers}" '
            f'aria-label="{esc(label,quote=True)}">Tap to reveal</button></div>')

def read_recall():
    drill=defaultdict(list)
    sheet={}
    for line in read('recall.data').splitlines():
        if line.startswith('DRILL|'):
            _,code,kind,q,a,tid=line.split('|',5)
            drill[code].append((kind,q,a,tid))
        elif line.startswith('SHEET|'):
            _,code,title=line.split('|',2)
            current=sheet[code]=[title,[],None]
        elif line.startswith('S|'):
            _,name,content=line.split('|',2)
            current[1].append((name,content))
        elif line.startswith('L|'):
            current[2]=line[2:].split('>')
    assert all(len(drill[code])==5 for code in codes)
    return drill,sheet

