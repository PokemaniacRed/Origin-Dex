#!/usr/bin/env python3
"""Adds the dexes that are re-orderings or subsets of ones already in dexdata.json:
  gsc-nat      Gen 2 National 1-251 (the Johto dex in National order)
  frlg-kanto   FireRed/LeafGreen Kanto 151
  sm-alola     Sun/Moon Alola dex (302)
and widens e-hoenn to Ruby/Sapphire/Emerald. Safe to re-run."""
import json, os, sys, csv, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from derive_lib import ROOT, method_flags, tag_lists, exclusives
P = os.path.join(ROOT, 'src/data/dexdata.json')
D = json.load(open(P, encoding='utf-8')); M = D['mons']
NEW = {'gsc-nat', 'frlg-kanto', 'sm-alola'}
D['dex'] = [d for d in D['dex'] if d['id'] not in NEW]
dx = {d['id']: d for d in D['dex']}
sid = lambda k: int(k.split('-')[0])

def finish(d, vers, cc_from=None, mt_fallback=None):
    keys = [e[1] for e in d['e']]
    mt = method_flags(D, keys, vers)
    if mt_fallback:
        for k, s in mt.items():
            if s == 'n' and mt_fallback.get(k) in ('e', 'b'): mt[k] = mt_fallback[k]
    d['mt'] = mt; d['rp'], d['mp'] = tag_lists(D, keys, vers)
    vx = exclusives(D, keys, vers) if len(vers) > 1 else {}
    if vx: d['vx'] = vx
    else: d.pop('vx', None)
    if cc_from is not None: d['cc'] = [k for k in cc_from if k in keys and any(c in mt.get(k, '') for c in 'gswfrh2zqjc')]
    return d

def split(d):
    e = d['e']; fs = d['fs']; ts = d.get('ts') or len(e)
    return e[:fs], e[fs:ts], e[ts:]

# ---- Gen 2 National: same Pokémon as the Johto dex, National order
g = dx['gsc']; main, forms, trades = split(g)
main2 = sorted(([sid(e[1])] + e[1:] for e in main), key=lambda e: e[0])
forms2 = sorted(([sid(e[1])] + e[1:] for e in forms), key=lambda e: e[0])
gn = copy.deepcopy({k: v for k, v in g.items() if k != 'e'})
gn.update(id='gsc-nat', name='National', sub='Gold · Silver · Crystal · #001–251', nat=True, e=main2 + forms2 + trades)
g.update(name='Johto', sub='Gold · Silver · Crystal · New Pokédex order', nat=False)

# ---- FRLG Kanto 151
n3 = dx['gba-nat']; main, forms, trades = split(n3)
fk = dict(id='frlg-kanto', gen=3, group='Gen 3', name='Kanto', sub='FireRed · LeafGreen', nat=False, done=False, shiny=False)
fm = [e for e in main if sid(e[1]) <= 151]; ff = [e for e in forms if sid(e[1]) <= 151]; ft = [e for e in trades if e[1].startswith('t:frlg')]
fk['e'] = fm + ff + ft; fk['fs'] = len(fm); fk['ts'] = len(fm) + len(ff)
FR = ['firered', 'leafgreen']
finish(fk, FR, cc_from=[])  # Cute Charm's field effect starts in Emerald
for e in fk['e']:   # notes written for the whole GBA era: keep only ones that still hold for FRLG alone
    pass

# ---- Hoenn dex now covers Ruby, Sapphire and Emerald
h = dx['e-hoenn']; main, forms, trades = split(h)
rs = [e for e in n3['e'] if e[1].startswith('t:rs')]
h['e'] = main + forms + rs + [e for e in trades if not e[1].startswith('t:rs')]
h.update(name='Hoenn', sub='Ruby · Sapphire · Emerald')
finish(h, ['ruby', 'sapphire', 'emerald'], cc_from=h.get('cc', []))

# ---- Sun/Moon Alola
u = dx['usum-alola']; main, forms, trades = split(u)
rows = [r for r in csv.DictReader(open(os.path.join(ROOT, '..', 'ext/pokeapi/data/v2/csv/pokemon_dex_numbers.csv'))) if r['pokedex_id'] == '16']
num = {int(r['species_id']): int(r['pokedex_number']) for r in rows}
assert len(num) == 302, len(num)
USUM_ONLY = {'745-dusk', '25-partner-cap'}
sm_main = sorted(([num[sid(e[1])]] + e[1:] for e in main if sid(e[1]) in num), key=lambda e: e[0])
assert len(sm_main) == 302, len(sm_main)
sm_forms = sorted(([num[sid(e[1])]] + e[1:] for e in forms if sid(e[1]) in num and e[1] not in USUM_ONLY), key=lambda e: e[0])
sm_tr = [e for e in dx['g7-nat']['e'] if e[1].startswith('t:sm')]
sm = dict(id='sm-alola', gen=7, group='Gen 7', name='Alola', sub='Sun · Moon', nat=False, done=False, shiny=False,
          e=sm_main + sm_forms + sm_tr, fs=len(sm_main), ts=len(sm_main) + len(sm_forms))
finish(sm, ['sun', 'moon'], cc_from=u.get('cc', []), mt_fallback=u['mt'])
u.update(name='Alola', sub='Ultra Sun · Ultra Moon')

# ---- naming and order
dx['rby'].update(name='National', sub='Red · Blue · Yellow · #001–151')
dx['gba-nat'].update(name='National', sub='Ruby through LeafGreen, Colosseum, XD · #001–386')
dx['ds-nat'].update(name='National', sub='Diamond through SoulSilver · #001–493')
dx['g5-nat'].update(name='National', sub='Black through White 2 · #001–649')
dx['g6-nat'].update(name='National', sub='X through Alpha Sapphire · #001–721')
dx['g7-nat'].update(name='National', sub='Sun through Ultra Moon, Let’s Go · #001–809')
dx['pt-sinnoh'].update(sub='Platinum (with Diamond · Pearl locations)')
dx['bw-unova'].update(name='Unova', sub='Black · White'); dx['b2w2-unova'].update(name='Unova', sub='Black 2 · White 2')
dx['oras-hoenn'].update(name='Hoenn', sub='Omega Ruby · Alpha Sapphire')
order = ['rby', 'gsc', 'gsc-nat', 'e-hoenn', 'frlg-kanto', 'gba-nat', 'pt-sinnoh', 'hgss-johto', 'ds-nat', 'bw-unova', 'b2w2-unova', 'g5-nat',
         'kalos-central', 'kalos-coastal', 'kalos-mountain', 'oras-hoenn', 'g6-nat', 'sm-alola', 'usum-alola', 'g7-nat']
allx = {d['id']: d for d in D['dex'] + [gn, fk, sm]}
D['dex'] = [allx[i] for i in order] + [d for d in D['dex'] if d['id'] not in order]
json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for i in ['gsc-nat', 'frlg-kanto', 'e-hoenn', 'sm-alola']:
    d = allx[i]; print(i, len(d['e']), d['fs'], d.get('ts'), 'vx', len(d.get('vx', {})), 'rp', len(d['rp']), 'mp', len(d['mp']), 'cc', len(d.get('cc', [])))

# ---- hand fixes
D = json.load(open(P, encoding='utf-8')); dx = {d['id']: d for d in D['dex']}
for i in ('sm-alola', 'usum-alola', 'g7-nat'):          # Minior's cores are filed under a form id in the encounter files
    for k in dx[i]['mt']:
        if D['mons'][k]['n'] == 'Minior' and dx[i]['mt'][k] == 'n': dx[i]['mt'][k] = 'g'
for k in ('385', '386'): dx['e-hoenn'].get('vx', {}).pop(k, None)
fk = dx['frlg-kanto']
for e in fk['e']:
    if e[1] in ('83', '108', '122', '124') and len(e) == 2:
        e += ['FireRed/LeafGreen only hand this out as an in-game trade (not your OT) — see the Trades box', 0, None, None, 'event']
    if e[1] == '151': e[2:] = ['Not in FireRed/LeafGreen. An own-OT Mew in Gen 3 needs Emerald’s Old Sea Map (old JP event)', 0, None, None, 'event']
json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
