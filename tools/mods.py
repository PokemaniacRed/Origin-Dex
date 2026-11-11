# Encounter+ : lead abilities that force a type (Static, Magnet Pull, and Sword/Shield's Flash Fire, Harvest,
# Lightning Rod, Storm Drain). 50% of encounters are pulled to that type when the table has one.
import csv, json, collections
src = open('repel.py').read().split('import itertools')[0]
src = src.replace("REPEL_VERS = {", "REPEL_VERS_OLD = {").replace("REPEL_METH = {", "REPEL_METH_OLD = {")
SW = ['sword', 'shield', 'the-isle-of-armor-sword', 'the-isle-of-armor-shield', 'the-crown-tundra-sword', 'the-crown-tundra-shield']
REPEL_VERS = {'emerald', 'diamond', 'pearl', 'platinum', 'heartgold', 'soulsilver', 'black', 'white', 'black-2', 'white-2', 'x', 'y',
              'omega-ruby', 'alpha-sapphire', 'sun', 'moon', 'ultra-sun', 'ultra-moon', *SW}
REPEL_METH = {'walk': 'grass / cave', 'surf': 'surfing', 'dark-grass': 'dark grass', 'rough-terrain': 'rough terrain',
              'yellow-flowers': 'yellow flowers', 'purple-flowers': 'purple flowers', 'red-flowers': 'red flowers',
              'old-rod': 'Old Rod', 'good-rod': 'Good Rod', 'super-rod': 'Super Rod', 'rock-smash': 'Rock Smash'}
exec(src)
types = collections.defaultdict(set)
for r in csv.DictReader(open(D + 'pokemon_types.csv')): types[r['pokemon_id']].add(r['type_id'])
ABIL = [('Static', '13', None), ('Magnet Pull', '9', None), ('Lightning Rod', '13', SW), ('Flash Fire', '10', SW),
        ('Harvest', '12', SW), ('Storm Drain', '11', SW)]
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
        for ab, ty, only in ABIL:
            if only and v not in only: continue
            if ab == 'Static' and v in SW: pass
            typed = {p: x for p, x in base.items() if ty in types[p]}
            tt = sum(typed.values())
            if not tt or tt == tot: continue
            for p, x in typed.items():
                b0 = x / tot; sh = 0.5 * b0 + 0.5 * x / tt
                if sh - b0 >= 0.005:
                    row = [ab, place, m, cs, round(sh * 100), round(b0 * 100)]
                    k = (ab, place, m); cur = out[v][p].get(k)
                    if not cur or row[4] > cur[4] or (row[4] == cur[4] and len(row[3]) < len(cur[3])): out[v][p][k] = row
res = {v: {p: sorted(rows.values(), key=lambda x: -x[4]) for p, rows in per.items()} for v, per in out.items()}
json.dump(res, open('app/enc/mods.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print({v: len(p) for v, p in res.items()}); print(res.get('platinum', {}).get('81', [])[:3]); print(res.get('sword', {}).get('172', [])[:2])
