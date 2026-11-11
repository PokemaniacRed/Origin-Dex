import csv, json, re, os
D = '/home/claude/data/pk/data/v2/csv/'
SP = '/home/claude/data/'
rd = lambda f: list(csv.DictReader(open(D + f, encoding='utf-8')))

vg = {r['id']: r for r in rd('version_groups.csv')}
vgord = {k: int(v['order']) for k, v in vg.items()}
species = {r['id']: r for r in rd('pokemon_species.csv')}
pokemon = {r['id']: r for r in rd('pokemon.csv')}
spname = {r['pokemon_species_id']: r['name'] for r in rd('pokemon_species_names.csv') if r['local_language_id'] == '9'}
fname = {r['pokemon_form_id']: r['form_name'] for r in rd('pokemon_form_names.csv') if r['local_language_id'] == '9'}
dexnums = rd('pokemon_dex_numbers.csv')
base = set(open(SP + 'base.txt').read().split())
shiny = set(open(SP + 'shiny.txt').read().split())
female = set(open(SP + 'female.txt').read().split())
sfemale = set(open(SP + 'sfemale.txt').read().split())

EXCL = re.compile(r'^(arceus-|genesect-|silvally-|kyurem-(black|white)|calyrex-(ice|shadow)|necrozma-(dusk|dawn)|'
                  r'giratina-origin|dialga-origin|palkia-origin|mothim-|scatterbug-|spewpa-|koraidon-|miraidon-|ogerpon-|'
                  r'eternatus-eternamax|rockruff-own-tempo|pichu-spiky|zygarde-(10|50)-power|greninja-battle)|'
                  r'totem|starter|-meteor$|^pikachu-(rock-star|belle|pop-star|phd|libre|cosplay)$')
INTRO_OVERRIDE = {'floette-eternal': '30'}

# forms per species: list of dicts {key, label, intro_vg_order, region, sprite, ssprite}
forms = {}
def sprite_for(sid, pid, fident, fem=False):
    def pick(pool, fpool, prefix):
        if fem and f'{sid}.png' in fpool: return prefix + 'female/' + f'{sid}.png'
        if pid != sid and f'{pid}.png' in pool: return prefix + f'{pid}.png'
        if fident and f'{sid}-{fident}.png' in pool: return prefix + f'{sid}-{fident}.png'
        return prefix + f'{sid}.png'
    return pick(base, female, ''), pick(shiny, sfemale, 'shiny/')

for r in rd('pokemon_forms.csv'):
    p = pokemon[r['pokemon_id']]; sid = p['species_id']; ident = r['identifier']
    if int(sid) > 1025: continue
    if r['is_battle_only'] == '1' or r['is_mega'] == '1': continue
    is_def = r['is_default'] == '1' and p['is_default'] == '1'
    if ident == 'minior-red-meteor': continue  # cores replace the meteor default
    if not is_def and EXCL.search(ident): continue
    if ident.startswith('alcremie-') and not re.match(r'alcremie-vanilla-cream-\w+-sweet$', ident): continue
    intro = INTRO_OVERRIDE.get(ident, r['introduced_in_version_group_id'])
    fid = r['form_identifier']
    label = '' if is_def else (fname.get(r['id']) or fid.replace('-', ' ').title())
    if ident == 'minior-red': label = 'Red Core'
    region = next((x for x in ('alola', 'galar', 'hisui', 'paldea') if x in (fid or '')), '')
    key = sid if is_def else f'{sid}-{fid}'
    s, ss = sprite_for(int(sid), int(r['pokemon_id']), fid)
    forms.setdefault(sid, []).append(dict(key=key, label=label, o=vgord[intro], region=region, s=s, ss=ss,
                                          order=int(r['order']) if r['order'] else 0, default=is_def))

for sid, sp in species.items():
    if int(sid) > 1025 or sp['has_gender_differences'] != '1': continue
    if any(f['key'].endswith('-female') for f in forms[sid]): continue
    # a female caught in any game shows its difference once moved forward, so it counts from the species' first game
    intro_o = vgord[next(r['introduced_in_version_group_id'] for r in rd('pokemon_forms.csv') if r['pokemon_id'] == sid and r['is_default'] == '1')]
    s, ss = sprite_for(int(sid), int(sid), '', fem=True)
    d = next(f for f in forms[sid] if f['default'])
    forms[sid].insert(forms[sid].index(d) + 1, dict(key=f'{sid}-fem', label='♀', o=intro_o, region='', s=s, ss=ss, order=d['order'], default=False))

for sid in forms:
    forms[sid].sort(key=lambda f: (not f['default'] and f['key'] != f'{sid}-fem', f['order']))
# minior: make red core first
DEX = [
  # id, gen, group, name, sub, pokedex_id or ('nat', max), vg
  ('rby', 1, 'Gen 1', 'Kanto', 'Red · Blue · Yellow', 2, '2'),
  ('gsc', 2, 'Gen 2', 'Johto', 'Gold · Silver · Crystal', 3, '4'),
  ('e-hoenn', 3, 'Gen 3', 'Hoenn', 'Emerald', 4, '6'),
  ('gba-nat', 3, 'Gen 3', 'GBA National', 'Ruby through LeafGreen', ('nat', 386), '7'),
  ('pt-sinnoh', 4, 'Gen 4', 'Sinnoh', 'Platinum', 6, '9'),
  ('hgss-johto', 4, 'Gen 4', 'Johto', 'HeartGold · SoulSilver', 7, '10'),
  ('ds-nat', 4, 'Gen 4', 'DS National', 'Diamond through SoulSilver', ('nat', 493), '10'),
  ('bw-unova', 5, 'Gen 5', 'Unova', 'Black · White', 8, '11'),
  ('b2w2-unova', 5, 'Gen 5', 'New Unova', 'Black 2 · White 2', 9, '14'),
  ('g5-nat', 5, 'Gen 5', 'Gen 5 National', 'Unova era', ('nat', 649), '14'),
  ('kalos-central', 6, 'Gen 6', 'Central Kalos', 'X · Y', 12, '15'),
  ('kalos-coastal', 6, 'Gen 6', 'Coastal Kalos', 'X · Y', 13, '15'),
  ('kalos-mountain', 6, 'Gen 6', 'Mountain Kalos', 'X · Y', 14, '15'),
  ('oras-hoenn', 6, 'Gen 6', 'Hoenn', 'Omega Ruby · Alpha Sapphire', 15, '16'),
  ('g6-nat', 6, 'Gen 6', 'Gen 6 National', '3DS Kalos era', ('nat', 721), '16'),
  ('usum-alola', 7, 'Gen 7', 'Alola', 'Ultra Sun · Ultra Moon', 21, '18'),
  ('g7-nat', 7, 'Gen 7', 'Gen 7 National', 'with Meltan & Melmetal', ('nat', 809), '19'),
  ('swsh-galar', 8, 'Switch', 'Galar', 'Sword · Shield', 27, '20'),
  ('swsh-ioa', 8, 'Switch', 'Isle of Armor', 'Sword · Shield DLC', 28, '21'),
  ('swsh-ct', 8, 'Switch', 'Crown Tundra', 'Sword · Shield DLC', 29, '22'),
  ('bdsp-sinnoh', 8, 'Switch', 'Sinnoh', 'Brilliant Diamond · Shining Pearl', 5, '23'),
  ('bdsp-nat', 8, 'Switch', 'BDSP National', 'Brilliant Diamond · Shining Pearl', ('nat', 493), '23'),
  ('pla-hisui', 8, 'Switch', 'Hisui', 'Legends: Arceus', 30, '24'),
  ('sv-paldea', 9, 'Switch', 'Paldea', 'Scarlet · Violet', 31, '25'),
  ('sv-kitakami', 9, 'Switch', 'Kitakami', 'The Teal Mask', 32, '26'),
  ('sv-blueberry', 9, 'Switch', 'Blueberry', 'The Indigo Disk', 33, '27'),
  ('za-lumiose', 9, 'Switch', 'Lumiose', 'Legends: Z-A', 34, '30'),
  ('za-hyperspace', 9, 'Switch', 'Hyperspace', 'Mega Dimension', 35, '31'),
  ('shiny-nat', 9, 'Shiny', 'Shiny National', 'Every species and form in HOME', ('nat', 1025), '31'),
]
NO_REGIONAL = {'bdsp-sinnoh', 'bdsp-nat'}
NO_AG = {'pla-hisui'}

out_dex = []; used = {}
for did, gen, grp, name, sub, src, v in DEX:
    lim = vgord[v]
    if isinstance(src, tuple):
        rows = [(i, str(i)) for i in range(1, src[1] + 1)]
    else:
        rows = sorted(((int(r['pokedex_number']), r['species_id']) for r in dexnums if r['pokedex_id'] == str(src)))
    entries = []
    for num, sid in rows:
        for f in forms[sid]:
            if f['o'] > lim and not f['default']: continue
            if did in NO_REGIONAL and f['region']: continue
            if did in NO_AG and f['region'] in ('alola', 'galar', 'paldea'): continue
            entries.append([num, f['key']])
            used[f['key']] = (sid, f)
    out_dex.append(dict(id=did, gen=gen, group=grp, name=name, sub=sub, nat=isinstance(src, tuple),
                        done=(grp == 'Switch'), shiny=(grp == 'Shiny'), e=entries))
    print(f'{did:16} species={len(rows):4} entries={len(entries)}')

mons = {k: dict(n=spname[sid], f=f['label'], s=f['s'], ss=f['ss']) for k, (sid, f) in used.items()}
json.dump(dict(dex=out_dex, mons=mons), open('/home/claude/dexdata.json', 'w'), ensure_ascii=False)
need = sorted({m['s'] for m in mons.values()} | {m['ss'] for m in mons.values()})
open('/home/claude/need.txt', 'w').write('\n'.join('sprites/pokemon/' + p for p in need) + '\n')
print('forms', len(mons), 'sprites needed', len(need))
