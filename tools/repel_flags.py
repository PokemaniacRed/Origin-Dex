import json
d = json.load(open('dexdata6.json')); M = d['mons']; R = json.load(open('app/enc/repel.json')); MO = json.load(open('app/enc/mods.json'))
V = {'rby':['red','blue','yellow'],'gsc':['gold','silver','crystal'],'e-hoenn':['emerald'],'gba-nat':['ruby','sapphire','emerald','firered','leafgreen'],
     'pt-sinnoh':['platinum'],'hgss-johto':['heartgold','soulsilver'],'ds-nat':['diamond','pearl','platinum','heartgold','soulsilver'],
     'bw-unova':['black','white'],'b2w2-unova':['black-2','white-2'],'g5-nat':['black','white','black-2','white-2'],
     'kalos-central':['x','y'],'kalos-coastal':['x','y'],'kalos-mountain':['x','y'],'oras-hoenn':['omega-ruby','alpha-sapphire'],
     'g6-nat':['x','y','omega-ruby','alpha-sapphire'],'usum-alola':['ultra-sun','ultra-moon'],'g7-nat':['sun','moon','ultra-sun','ultra-moon'],
     'bdsp-sinnoh':['brilliant-diamond','shining-pearl'],'bdsp-nat':['brilliant-diamond','shining-pearl'],
     'swsh-galar':['sword','shield'],'swsh-ioa':['the-isle-of-armor-sword','the-isle-of-armor-shield'],'swsh-ct':['the-crown-tundra-sword','the-crown-tundra-shield']}
ALL = sorted(set(R) | set(MO))
import os
NOWILD = {'Gift', 'Gift egg', 'One-time encounter', 'In-game trade', 'Gift / one-time encounter', 'Roaming (land)', 'Roaming (water)', 'Snag (Shadow)', 'Max Raid den'}
ENC = {f[:-5]: {p for p, rows in json.load(open('app/enc/' + f)).items() if any(r[1] not in NOWILD for r in rows)} for f in os.listdir('app/enc') if f.endswith('.json') and f not in ('repel.json', 'mods.json', 'versions.json')}
V3 = {'e-hoenn':['emerald'],'gba-nat':['ruby','sapphire','emerald','firered','leafgreen'],'za-lumiose':['legends-za'],'za-hyperspace':['legends-za'],
      'pla-hisui':['legends-arceus'],'sv-paldea':['scarlet-violet'],'sv-kitakami':['scarlet-violet'],'sv-blueberry':['scarlet-violet']}
for x in d['dex']:
    vs = ALL if x.get('shiny') else [] if x.get('cross') else V.get(x['id'], [])
    x['rp'] = [e[1] for e in x['e'] if not e[1].startswith('t:') and any(str(M[e[1]]['p']) in R.get(v, {}) for v in vs)]
    x['mp'] = [e[1] for e in x['e'] if not e[1].startswith('t:') and any(str(M[e[1]]['p']) in MO.get(v, {}) for v in vs)]
    # Cute Charm (Gen 3 onward): a lead of the opposite gender makes ~2/3 of wild encounters the other gender
    if x['id'] not in ('rby', 'gsc') and not x.get('cross'):
        ev = vs or V3.get(x['id'], [])
        x['cc'] = [e[1] for e in x['e'] if not e[1].startswith('t:') and (e[1].endswith('-fem') or e[1].endswith('-female'))
                   and any(str(M[e[1]]['p']) in ENC.get(v, ()) for v in ev)]
    print(x['id'], len(x['rp']), len(x['mp']), len(x.get('cc', [])))
json.dump(d, open('dexdata8.json', 'w'), ensure_ascii=False, separators=(',', ':'))
