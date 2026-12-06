from build_parts import *

def read_papers():
    results={}
    for letter in 'AB':
        for line in read(f'mocks-{letter.lower()}.data').splitlines():
            if not line:
                continue
            if line.startswith('PAPER|'):
                _,code,ref=line.split('|')
                assert ref==letter
                mc,questions=[],[]
                results[code,letter]=(mc,questions)
            elif line=='Q':
                questions.append([])
            elif line.startswith('MC|'):
                _,q,explanation,*options,correct=line.split('|')
                assert len(options)==4 and correct in 'ABCD'
                mc.append((q,explanation,options,correct))
            else:
                m,rest=line.split('|',1)
                prompt,*pieces=re.split(r'\|(?=\d+~)',rest)
                rubric=[]
                for piece in pieces:
                    n,description=piece.split('~',1)
                    rubric.append((int(n),description))
                assert sum(n for n,_ in rubric)==int(m),(code,prompt)
                questions[-1].append((int(m),prompt,rubric))
        for code in codes:
            mc,questions=results[code,letter]
            assert len(mc)==(6 if code=='CIAEC59' else 0) and len(questions)==3
            target={'CI51':[[5,5,5]]*3,'CI52':[[5,6,4],[4,5,6],[5,6,4]],'CI53':[[6,3,6],[3,6,6],[5,5,5]],'CI54':[[6,6,3]]*3,
                    'AL58':[[8,7]]*3,'CIE554':[[5,5,5]]*3,'CIAEC59':[[6,6]]*3}
            assert [[m for m,*_ in q] for q in questions]==target[code]
    return results

def paper(code, letter, content):
    mc,groups=content
    pid=f'mock-{letter.lower()}-{code.lower()}'
    instructions=('Answer all six Part A MCQs and any two full Part B questions. Each full question is 12 marks.'
                  if mc else 'Answer any two full questions. Each full question is 15 marks.')
    disclaimer=' · practice allocation based on official internal rules' if code=='CIE554' else ''
    keys,prompts=[],[]
    if mc:
        prompts.append('<div class="question"><h5>Part A · 6 compulsory marks</h5><ol>')
        keys.append('<h5>Part A · MCQ answers</h5>')
        for i,(q,why,options,correct) in enumerate(mc,1):
            opts=''.join(f'<span>{a}. {esc(o)}</span>' for a,o in zip('ABCD',options))
            prompts.append(f'<li>{esc(q)}<div class="mc-options">{opts}</div></li>')
            option=options['ABCD'.index(correct)]
            keys.append(answer(f'<p><strong>{i}. {correct}. {esc(option)} [1M]</strong> {esc(why)}</p>',
                               f'Mock {letter} {code} MCQ {i} answer'))
        prompts.append('</ol></div><h5>Part B · 24 attempted marks</h5>')
        keys.append('<h5>Part B · Written marking scheme</h5>')
    for n,group in enumerate(groups,1):
        prompts.append(f'<div class="question"><h5>Question {n} · {12 if mc else 15} marks</h5><ol type="a">')
        keys.append(f'<h5>Question {n}</h5>')
        for i,(m,q,rubric) in enumerate(group):
            key=f'{n}{chr(97+i)}'
            prompts.append(f'<li>{esc(q)} <span class="qmark">[{m}M]</span></li>')
            bullets=''.join(f'<li><strong>[{pm}M]</strong> {esc(d)}</li>' for pm,d in rubric)
            keys.append(answer(f'<p class="key-label">{key} · {m} marks</p><ul class="rubric">{bullets}</ul>',
                               f'Mock {letter} {code} question {key} answer'))
        prompts.append('</ol></div>')
    return (
        f'<article class="paper" id="{pid}"><header class="paper-head">'
        f'<h4>{code} · {esc(courses[code][0])} · Mock {letter}</h4>'
        f'<p><strong>30 marks · 60 minutes</strong>{disclaimer}</p><p>{instructions}</p></header>'
        '<div class="paper-questions">'+''.join(prompts)+'</div>'
        f'<section class="answer-key" id="{pid}-key"><h5 class="key-title">{code} · Mock {letter} marking scheme</h5>'
        '<p>Credit equivalent reasoning and give partial credit for valid steps. Score the required number of complete options.</p>'
        +''.join(keys)+'</section></article>'
    )

def fonts_css():
    css=read('google-latin.css')
    for i,url in enumerate(json.loads(read('google-font-index.json'))):
        css=css.replace(url,'data:font/woff2;base64,'+b64encode((work/f'google-{i}.woff2').read_bytes()).decode())
    for name in ('DM Sans','Fraunces','JetBrains Mono'):
        css=css.replace(f"'{name}'",f"'{name} Study'")
    katex=read('katex.css')
    katex=re.sub(r'(url\(fonts/[^)]+\.woff2\) format\("woff2"\)),url\(fonts/[^)]+\.woff\) format\("woff"\),url\(fonts/[^)]+\.ttf\) format\("truetype"\)',r'\1',katex)
    katex=re.sub(r'url\(fonts/([^)]+\.woff2)\)',
                 lambda m:'url(data:font/woff2;base64,'+b64encode((work/m[1]).read_bytes()).decode()+')',katex)
    return css+'\n'+katex

def evidence_counts():
    path=work/'pyq-evidence.jsonl'
    rows=defaultdict(list)
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        record=json.loads(line)
        if record['course'] in codes and record['unit'] in (3,4,5):
            rows[record['course']].append(record)
    result=[]
    for code in codes:
        if code not in rows:
            continue
        records=rows[code]
        tags=defaultdict(set)
        for r in records:
            for tag in r['topics']:
                if not tag.startswith('Other'):
                    tags[tag].add(r['paper_id'])
        best=sorted(tags.items(),key=lambda pair:(-len(pair[1]),pair[0]))[:4]
        result.append([code,str(len({r['paper_id'] for r in records})),str(len(records)),
                       '; '.join(f'{tag} ({len(ids)})' for tag,ids in best)])
    return result

