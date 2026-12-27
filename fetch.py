# -*- coding: utf-8 -*-
"""Download the two source books exactly as used. Run: python3 fetch.py
Writes raw/rio2016.pdf and raw/tokyo2020.pdf and prints their sha256."""
import hashlib, os, urllib.request
URLS={
 'raw/rio2016.pdf':'https://digital.la84.org/digital/api/collection/p17103coll8/id/100249/download',
 'raw/tokyo2020.pdf':'https://digital.la84.org/digital/api/collection/p17103coll8/id/87374/download',
}
PAGES={
 'raw/rio2016.pdf':'https://digital.la84.org/digital/collection/p17103coll8/id/100249/',
 'raw/tokyo2020.pdf':'https://digital.la84.org/digital/collection/p17103coll8/id/87374/',
}
os.makedirs('raw',exist_ok=True)
for path,url in URLS.items():
    print('GET',url)
    with urllib.request.urlopen(url) as r, open(path,'wb') as f:
        f.write(r.read())
    h=hashlib.sha256(open(path,'rb').read()).hexdigest()
    print(f'  {path}: {os.path.getsize(path):,} bytes sha256={h}')
    print(f'  library page: {PAGES[path]}')
