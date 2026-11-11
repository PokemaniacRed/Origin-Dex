# Repel trick: Repel blocks wild Pokémon below the lead's level. For each area/method/condition, try every
# lead level and record Pokémon that become the only (or majority) encounter.
import csv, json, collections, struct
D = '/home/claude/data/pk/data/v2/csv/'
rd = lambda f: csv.DictReader(open(D + f, encoding='utf-8'))
ver = {r['id']: r['identifier'] for r in rd('versions.csv')}
slots = {r['id']: r for r in rd('encounter_slots.csv')}
meth = {r['id']: r['identifier'] for r in rd('encounter_methods.csv')}
areas = {r['id']: r for r in rd('location_areas.csv')}
aprose = {r['location_area_id']: r['name'] for r in rd('location_area_prose.csv') if r['local_language_id'] == '9'}
lname = {r['location_id']: r['name'] for r in rd('location_names.csv') if r['local_language_id'] == '9'}
cval = {r['id']: r['identifier'] for r in rd('encounter_condition_values.csv')}
cvprose = {r['encounter_condition_value_id']: r['name'] for r in rd('encounter_condition_value_prose.csv') if r['local_language_id'] == '9'}
ccat = {r['id']: r['encounter_condition_id'] for r in rd('encounter_condition_values.csv')}
cdef = {r['id'] for r in rd('encounter_condition_values.csv') if r['is_default'] == '1'}
cond = collections.defaultdict(list)
for r in rd('encounter_condition_value_map.csv'): cond[r['encounter_id']].append(r['encounter_condition_value_id'])
REPEL_VERS = {'red','blue','yellow','gold','silver','crystal','ruby','sapphire','emerald','firered','leafgreen','diamond','pearl','platinum',
              'heartgold','soulsilver','black','white','black-2','white-2','x','y','omega-ruby','alpha-sapphire','sun','moon','ultra-sun','ultra-moon'}
REPEL_METH = {'walk': 'grass / cave', 'surf': 'surfing', 'dark-grass': 'dark grass', 'rough-terrain': 'rough terrain',
              'yellow-flowers': 'yellow flowers', 'purple-flowers': 'purple flowers', 'red-flowers': 'red flowers'}
CONDX = {'swarm-no', 'radar-off', 'slot2-none', 'radio-off', 'story-progress-none', 'other-none', 'item-none', 'weather-normal'}
tables = collections.defaultdict(list)   # (version, place, method, cond) -> [(pid, lo, hi, rarity)]
for r in rd('encounters.csv'):
    v = ver[r['version_id']]; s = slots[r['encounter_slot_id']]; m = meth[s['encounter_method_id']]
    if v not in REPEL_VERS or m not in REPEL_METH: continue
    a = areas[r['location_area_id']]; place = lname.get(a['location_id'], '?'); sub = aprose.get(a['id'], ''); ident = a['identifier'] or ''
    if sub and place in sub: place = sub
    elif ident and ident != 'area': place = f"{place} · {ident.replace('-', ' ').upper() if len(ident) <= 4 else ident.replace('-', ' ').title()}"
    tables[(v, place, REPEL_METH[m], 'pokeapi')].append((r['pokemon_id'], int(r['min_level']), int(r['max_level']), int(s['rarity'] or 0), frozenset(cond[r['id']]), s['slot']))

# BDSP from PKHeX (slot order = DP slot order; DP rates)
PKW = '/home/claude/pkhex/PKHeX.Core/Resources/legality/wild/Gen8/'
exec(open('pkhex_enc.py').read().split("DANGER =")[0].split("pokemon = ")[0])
pokemon = {r['id']: r for r in rd('pokemon.csv')}
exec("forms_by_sp = collections.defaultdict(list)\n" + open('pkhex_enc.py').read().split("forms_by_sp = collections.defaultdict(list)\n")[1].split("DANGER =")[0])
def names(prefix):
    import os; out = {}; T = '/home/claude/pkhex/PKHeX.Core/Resources/text/locations/gen8b/'
    for i, line in enumerate(open(T + f'{prefix}_00000_en.txt', encoding='utf-8-sig').read().split('\n')): out[i] = line.strip()
    return out
nb = names('text_bdsp')
RATES = {1: [20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1], 2: [60, 30, 5, 4, 1]}
for v, f in (('brilliant-diamond', 'bd'), ('shining-pearl', 'sp')):
    b = open(PKW + f'encounter_{f}.pkl', 'rb').read(); n = struct.unpack_from('<H', b, 2)[0]
    for i in range(n):
        s, e = struct.unpack_from('<II', b, 4 + i * 4); a = b[s:e]
        loc, typ = struct.unpack_from('<H', a, 0)[0], a[2]
        if typ not in RATES: continue
        rates = RATES[typ]; sl = [struct.unpack_from('<HBB', a, j) for j in range(4, len(a) - 3, 4)]
        if len(sl) != len(rates): continue
        for (sp, lo, hi), rt in zip(sl, rates):
            tables[(v, nb.get(loc, '?'), 'grass / cave' if typ == 1 else 'surfing', f'table {i}')].append((pid_of(sp & 0x3FF, sp >> 11), lo, hi, rt, frozenset(), None))

import itertools
def scenarios(rows):
    # One value per condition category; for "cumulative" categories (Safari Zone blocks, Great Marsh daily slots)
    # the chosen value replaces only its own slots, so the default value stays selected too.
    CUMUL = {'18', '26'}
    cats = collections.defaultdict(set)
    for r in rows:
        for c in r[4]: cats[ccat[c]].add(c)
    keys = list(cats)
    for combo in itertools.product(*(sorted(cats[k]) for k in keys)):
        sel = set(combo)
        for k in keys:
            if k in CUMUL: sel |= {c for c in cats[k] if c in cdef}
        ok = [r for r in rows if r[4] <= sel]
        byslot = collections.defaultdict(list)
        for r in ok: byslot[r[5]].append(r)
        keep = []
        for sl, rs in byslot.items():
            if sl is None: keep += rs; continue
            score = lambda r: sum(1 for c in r[4] if c not in cdef)
            hi = max(score(r) for r in rs); keep += [r for r in rs if score(r) == hi]
        yield ', '.join(sorted(cvprose.get(c, cval[c]) for c in sel if c not in cdef and cval[c] not in CONDX)), [r[:4] for r in keep]



out = collections.defaultdict(lambda: collections.defaultdict(dict))
for (v, place, m, _), rows in tables.items():
    for cs, sl in scenarios(rows):
        tot = sum(r for *_, r in sl)
        if not tot: continue
        base = collections.Counter()
        for p, lo, hi, r in sl: base[p] += r
        best = {}
        for L in sorted({L for _, lo, hi, _ in sl for L in range(lo, hi + 1)}):
            el = collections.Counter()
            for p, lo, hi, r in sl:
                if hi >= L: el[p] += r * (hi - max(lo, L) + 1) / (hi - lo + 1)
            et = sum(el.values())
            for p, x in el.items():
                sh = x / et
                if p not in best or sh > best[p][1] + 1e-9: best[p] = (L, sh)
        for p, (L, sh) in best.items():
            b0 = base[p] / tot
            if sh >= 0.5 and sh - b0 >= 0.15:
                row = [place, m, cs, L, round(sh * 100), round(b0 * 100)]
                k = (place, m); cur = out[v][p].get(k)
                if not cur or row[4] > cur[4] or (row[4] == cur[4] and len(row[2]) < len(cur[2])): out[v][p][k] = row
res = {v: {p: sorted(rows.values(), key=lambda x: (-x[4], x[3])) for p, rows in per.items()} for v, per in out.items()}
json.dump(res, open('app/enc/repel.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print({v: len(p) for v, p in res.items()})
print('red Pikachu', res['red'].get('25')); print('emerald 371 Bagon', res['emerald'].get('371')); print('bd', list(res.get('brilliant-diamond', {}).items())[:2])
