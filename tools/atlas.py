import json, math
from PIL import Image
d = json.load(open('dexdata.json'))
C = 64; COLS = 40
for kind, field in (('reg', 's'), ('shiny', 'ss')):
    files = sorted({m[field] for m in d['mons'].values()})
    idx = {f: i for i, f in enumerate(files)}
    rows = math.ceil(len(files) / COLS)
    at = Image.new('RGBA', (COLS * C, rows * C), (0, 0, 0, 0))
    for f, i in idx.items():
        im = Image.open('data/sp/sprites/pokemon/' + f).convert('RGBA')
        bb = im.getbbox()
        if bb: im = im.crop(bb)
        if im.width > C or im.height > C:
            r = min(C / im.width, C / im.height)
            im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
        x = (i % COLS) * C + (C - im.width) // 2; y = (i // COLS) * C + (C - im.height) // 2
        at.paste(im, (x, y), im)
    at.save(f'{kind}.webp', 'WEBP', lossless=True, quality=100, method=6)
    for m in d['mons'].values(): m['i' if kind == 'reg' else 'j'] = idx[m[field]]
    print(kind, len(files), at.size)
for m in d['mons'].values(): del m['s'], m['ss']
d['cols'] = COLS
json.dump(d, open('dexdata2.json', 'w'), ensure_ascii=False, separators=(',', ':'))
