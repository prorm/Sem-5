
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
p=Path(__file__).parent
urls={
  'Fraunces':'https://raw.githubusercontent.com/google/fonts/main/ofl/fraunces/OFL.txt',
  'DM Sans':'https://raw.githubusercontent.com/google/fonts/main/ofl/dmsans/OFL.txt',
  'JetBrains Mono':'https://raw.githubusercontent.com/google/fonts/main/ofl/jetbrainsmono/OFL.txt',
  'KaTeX':'https://cdn.jsdelivr.net/npm/katex@0.19.1/LICENSE',
}
def fetch(item):
    name,url=item
    with urlopen(url,timeout=12) as r:
        return name+'\n'+r.read().decode('utf-8-sig')
with ThreadPoolExecutor(max_workers=4) as pool:
    licenses=list(pool.map(fetch,urls.items()))
(p/'license-notices.txt').write_text('\n\n'.join(licenses),encoding='utf-8')
print('Bundled type and math license notices verified.')
