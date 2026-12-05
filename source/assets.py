from urllib.request import Request, urlopen
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import re, json
p=Path(__file__).parent
base='https://cdn.jsdelivr.net/npm/katex@0.19.1/dist/'
agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
def fetch(url):
    with urlopen(Request(url, headers={'User-Agent':agent}), timeout=15) as r:
        return r.read()
def mathfiles():
    with ThreadPoolExecutor(max_workers=8) as pool:
        js, css = list(pool.map(lambda x:fetch(base+x), ['katex.min.js','katex.min.css']))
        (p/'katex.js').write_bytes(js)
        css=css.decode()
        fonts=set(re.findall(r'url\((fonts/[^)]+\.woff2)\)',css))
        for path, data in zip(fonts,pool.map(lambda x:fetch(base+x),fonts)):
            (p/Path(path).name).write_bytes(data)
        (p/'katex.css').write_text(css,encoding='utf-8')
def fonts():
    url='https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:ital,opsz,wght@0,9..144,500..700;1,9..144,500..700&family=JetBrains+Mono:wght@400;500;700&display=swap'
    stylesheet=fetch(url).decode()
    blocks=re.findall(r'/\* latin \*/\s*(@font-face\s*\{[^}]+\})',stylesheet)
    if not blocks:
        raise ValueError(stylesheet[:200])
    (p/'google-latin.css').write_text('\n'.join(blocks),encoding='utf-8')
    links=sorted(set(re.findall(r'url\((https://[^)]+)\)', '\n'.join(blocks))))
    with ThreadPoolExecutor(max_workers=8) as pool:
        for i, data in enumerate(pool.map(fetch,links)):
            (p/f'google-{i}.woff2').write_bytes(data)
    (p/'google-font-index.json').write_text(json.dumps(links),encoding='utf-8')
with ThreadPoolExecutor(max_workers=2) as pool:
    for f in [pool.submit(mathfiles),pool.submit(fonts)]:
        f.result()
print('Typography and math assets downloaded.')

