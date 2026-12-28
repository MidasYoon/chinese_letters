"""부분글자 CSV에 나오는 한자의 훈음을 모아 한자_훈음.json을 만든다.

훈음은 libhangul의 한자 사전(data/hanja/hanja.txt, BSD 3조항 라이선스)에서 가져온다.
CSV에 한자를 새로 넣었으면 저장소 맨 위에서 다시 실행한다.

    python3 tools/한자_훈음_만들기.py
"""
import csv, json, pathlib, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV = ROOT / '부분글자_분류안_모양_기준.csv'
OUT = ROOT / '한자_훈음.json'
SRC = 'https://raw.githubusercontent.com/libhangul/libhangul/main/data/hanja/hanja.txt'

text = urllib.request.urlopen(SRC, timeout=60).read().decode('utf-8')
dic = {}
for line in text.splitlines():
    if line.startswith('#'):
        continue
    p = line.split(':')
    if len(p) >= 3 and len(p[1]) == 1:
        dic.setdefault(p[1], []).append([p[0], p[2].strip()])

rows = list(csv.reader(CSV.open(encoding='utf-8-sig')))
head, rows = rows[0], rows[1:]
idx = {name: i for i, name in enumerate(head)}
kr = next(i for n, i in idx.items() if n.startswith('속한 한국'))
jp = next(i for n, i in idx.items() if n.startswith('속한 일본'))
chars = set()
for r in rows:
    chars.add(r[0])
    chars.update(r[kr].split())
    chars.update(r[jp].split())

data = {'_출처': 'libhangul 한자 사전 (data/hanja/hanja.txt), Copyright (c) 2005,2006 Choe Hwanjin, BSD 3조항 라이선스. 형식: 한자 → [[음, 뜻], ...]'}
missing = []
for c in sorted(chars):
    if c in dic:
        data[c] = dic[c]
    else:
        missing.append(c)
OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
print(f'{len(data) - 1}자 저장, 사전에 없는 글자 {len(missing)}자: {" ".join(missing)}')
