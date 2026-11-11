# Main boxes: one entry per species in dex order; every other form goes into Forms boxes after.
import json
d = json.load(open('dexdata3.json'))
REGION = {'usum-alola':'alola','swsh-galar':'galar','swsh-ioa':'galar','swsh-ct':'galar','pla-hisui':'hisui',
          'sv-paldea':'paldea','sv-kitakami':'paldea','sv-blueberry':'paldea'}
for x in d['dex']:
    if x.get('cross'): continue
    reg = REGION.get(x['id']); main, forms, seen = [], [], {}
    bysp = {}
    for e in x['e']: bysp.setdefault(e[0], []).append(e)
    for num, es in bysp.items():
        pick = es[0]
        if reg:  # in a regional dex, that region's form is the one that belongs in the main boxes
            pick = next((e for e in es if f'-{reg}' in e[1]), es[0])
        main.append(pick); forms += [e for e in es if e is not pick]
    x['e'] = main + forms; x['fs'] = len(main)
    print(f"{x['id']:16} main={len(main):5} forms={len(forms)}")
d['mons']['201']['f'] = 'A'
json.dump(d, open('dexdata4.json','w'), ensure_ascii=False, separators=(',',':'))
