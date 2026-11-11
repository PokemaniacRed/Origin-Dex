# Fills encounter data PokeAPI lacks (BDSP, Legends: Arceus, Scarlet/Violet + DLC, Legends: Z-A, and X/Y/OR/AS gaps)
# from PKHeX's legality tables: location + level range per species/form (no slot percentages exist there).
import csv, json, os, re, struct, collections
PK = '/home/claude/pkhex/PKHeX.Core/'; W = PK + 'Resources/legality/wild/'; T = PK + 'Resources/text/locations/'
D = '/home/claude/data/pk/data/v2/csv/'
rd = lambda f: csv.DictReader(open(D + f, encoding='utf-8'))
pokemon = {r['id']: r for r in rd('pokemon.csv')}
# species + game form index -> PokeAPI pokemon id
forms_by_sp = collections.defaultdict(list)
for r in rd('pokemon_forms.csv'):
    sid = pokemon[r['pokemon_id']]['species_id']
    if r['is_battle_only'] == '1' and r['is_mega'] != '1' and r['is_default'] != '1': continue
    forms_by_sp[int(sid)].append((int(r['form_order']), r['is_default'] != '1', int(r['pokemon_id']), r['pokemon_id']))
for k in forms_by_sp: forms_by_sp[k] = [(o, p) for o, _, _, p in sorted(forms_by_sp[k])]
def pid_of(sp, form):
    fl = forms_by_sp.get(sp) or [(0, str(sp))]
    return fl[form][1] if form < len(fl) else fl[0][1]

DANGER = {'18': 'Whirlwind', '46': 'Roar', '100': 'Teleport', '120': 'Self-Destruct', '153': 'Explosion', '194': 'Destiny Bond',
          '195': 'Perish Song', '262': 'Memento', '361': 'Healing Wish', '461': 'Lunar Dance', '509': 'Circle Throw',
          '515': 'Final Gambit', '525': 'Dragon Tail', '802': 'Misty Explosion'}
learn = collections.defaultdict(list)
for r in rd('pokemon_moves.csv'):
    if r['pokemon_move_method_id'] == '1' and r['version_group_id'] in ('15', '16', '23', '24', '25', '26', '27', '30', '31'):
        learn[(r['pokemon_id'], r['version_group_id'])].append((int(r['level']), int(r['order'] or 0), r['move_id']))
for k in learn: learn[k].sort()
def dangers(pid, vgs, lo, hi):
    ms = set()
    for vg in vgs:
        ls = learn.get((pid, vg)) or learn.get((pokemon[pid]['species_id'], vg)) or []
        for L in range(lo, hi + 1):
            seen = []
            for l, o, m in ls:
                if l > L: break
                if m in seen: seen.remove(m)
                seen.append(m)
            ms |= set(seen[-4:])
    return sorted({DANGER[m] for m in ms if m in DANGER})

def names(prefix):
    out = {}
    for base in (0, 30000, 40000, 60000):
        f = f'{prefix}_{base:05d}_en.txt'
        for d in os.listdir(T):
            p = os.path.join(T, d, f)
            if os.path.exists(p):
                for i, line in enumerate(open(p, encoding='utf-8-sig').read().split('\n')): out[base + i] = line.strip()
    return out

def linker(path, wide=True):
    b = open(path, 'rb').read(); n = struct.unpack_from('<H', b, 2)[0]; out = []
    for i in range(n):
        if wide: s, e = struct.unpack_from('<II', b, 4 + i * 4)
        else: s, e = struct.unpack_from('<HH', b, 4 + i * 2)
        out.append(b[s:e])
    return out

rows = collections.defaultdict(lambda: collections.defaultdict(dict))  # version -> pid -> key -> row
def add(ver, sp, form, place, meth, lo, hi, vgs, extra=''):
    if not sp or sp > 1025: return
    pid = pid_of(sp, form); k = (place, meth)
    r = rows[ver][pid].get(k)
    if r: r[2] = min(r[2], lo); r[3] = max(r[3], hi); r[6].add(extra) if extra else None; return
    rows[ver][pid][k] = [place, meth, lo, hi, None, vgs, {extra} if extra else set()]

M8B = {0: 'Any', 1: 'Grass / cave', 2: 'Surfing', 3: 'Old Rod', 4: 'Good Rod', 5: 'Super Rod', 6: 'Rock Smash', 7: 'Headbutt', 8: 'Honey tree'}
M6 = {0: 'Grass / cave', 1: 'Grass / cave', 2: 'Surfing', 3: 'Old Rod', 4: 'Good Rod', 5: 'Super Rod', 6: 'Rock Smash', 7: 'Horde', 8: 'Friend Safari'}

# --- BDSP
nb = names('text_bdsp')
for ver, files in (('brilliant-diamond', ['bd', 'bd_underground']), ('shining-pearl', ['sp', 'sp_underground'])):
    for f in files:
        for a in linker(W + f'Gen8/encounter_{f}.pkl'):
            loc, typ = struct.unpack_from('<H', a, 0)[0], a[2]
            place = nb.get(loc, f'Location {loc}'); meth = 'Grand Underground' if 'underground' in f else M8B.get(typ, 'Wild')
            for i in range(4, len(a) - 3, 4):
                v, lo, hi = struct.unpack_from('<HBB', a, i)
                add(ver, v & 0x3FF, v >> 11, place, meth, lo, hi, ['23'])
# --- Legends: Arceus
nl = names('text_la')
LA = {0: 'Wild', 1: 'Space-time distortion', 2: 'Landmark (shaking trees, ore…)', 3: 'Mass outbreak', 4: 'Massive mass outbreak'}
for a in linker(W + 'Gen8/encounter_la.pkl'):
    lc = a[0]; locs = list(a[1:1 + lc]); al = lc + 1; al += al & 1; b = a[al:]
    typ, cnt = b[0], b[1]
    for i in range(cnt):
        sp, form, alpha, lo, hi = struct.unpack_from('<HBBBB', b, 2 + i * 8)
        for loc in locs[:1]:
            add('legends-arceus', sp, form, nl.get(loc, f'Location {loc}'), LA.get(typ, 'Wild') + (' (alpha)' if alpha else ''), lo, hi, ['24'])
# --- Scarlet / Violet (+ Teal Mask, Indigo Disk)
ns = names('text_sv')
TIMES = ['day', 'night', 'evening', 'morning']
for a in linker(W + 'Gen9/encounter_wild_paldea.pkl'):
    loc = a[0]
    for i in range(4, len(a) - 7, 8):
        sp, form, g, lo, hi, tm, wx = struct.unpack_from('<HBBBBBB', a, i)
        not_at = [TIMES[t] for t in range(4) if tm & (1 << t)]
        add('scarlet-violet', sp, form, ns.get(loc, f'Location {loc}'), 'Wild', lo, hi, ['25', '26', '27'], ('Not at ' + '/'.join(not_at)) if not_at else '')
fx = open(W + 'Gen9/encounter_fixed_paldea.pkl', 'rb').read()
for i in range(0, len(fx) - 0x13, 0x14):
    sp, form, lvl = struct.unpack_from('<HBB', fx, i); locs = [x for x in fx[i + 0x10:i + 0x14] if x]
    if locs: add('scarlet-violet', sp, form, ns.get(locs[0], f'Location {locs[0]}'), 'Fixed spawn (one per spot)', lvl, lvl, ['25', '26', '27'])
# --- Legends: Z-A
nz = names('text_za')
for f, meth in (('za', 'Wild zone / city'), ('hyperspace_za', 'Hyperspace')):
    for a in linker(W + f'Gen9/encounter_{f}.pkl', wide=False):
        loc = struct.unpack_from('<H', a, 0)[0]
        for i in range(4, len(a) - 7, 8):
            sp, form, g, lo, hi, alpha, sh = struct.unpack_from('<HBBBBBB', a, i)
            add('legends-za', sp, form, nz.get(loc, f'Location {loc}'), meth + (' (alpha)' if alpha else ''), lo, hi, ['30', '31'])
# --- X/Y and OR/AS (only used where PokeAPI has nothing for that Pokémon)
nx = names('text_xy')
for ver, f in (('x', 'x'), ('y', 'y'), ('omega-ruby', 'or'), ('alpha-sapphire', 'as')):
    for a in linker(W + f'Gen6/encounter_{f}.pkl'):
        loc, typ = struct.unpack_from('<H', a, 0)[0], a[2]
        for i in range(4, len(a) - 3, 4):
            v, lo, hi = struct.unpack_from('<HBB', a, i)
            add('g6:' + ver, v & 0x3FF, v >> 11, nx.get(loc, f'Location {loc}'), M6.get(typ, 'Wild'), lo, hi, ['15'] if ver in 'xy' else ['16'])

# --- one-time / gift encounters written in PKHeX's C# tables
def statics(fname, ver_map, names_, vgs, style):
    src = open(PK + 'Legality/Encounters/Data/' + fname, encoding='utf-8').read()
    for line in src.split('\n'):
        if 'Location' not in line or '//' not in line: continue
        if style == 'kv':
            m = re.search(r'new\((\w+)\s*\)', line); sp = re.search(r'Species = (\d+)', line); lv = re.search(r'Level = (\d+)', line)
            if not (m and sp and lv): continue
            vers = ver_map.get(m.group(1), []); sp, form, lvl = int(sp.group(1)), int((re.search(r'Form = (\d+)', line) or [0, 0])[1]), int(lv.group(1))
        else:
            m = re.search(r'new\((\d+),\s*(\d+),\s*(\d+)', line)
            if not m: continue
            vers = ver_map['*']; sp, form, lvl = int(m.group(1)), int(m.group(2)), int(m.group(3))
        loc = re.search(r'Location = (\d+)', line)
        if not loc: continue
        place = names_.get(int(loc.group(1)), 'Special')
        for v in vers: add(v, sp, form, place, 'Gift / one-time encounter', lvl, lvl, vgs)
statics('Gen8/Encounters8b.cs', {'BDSP': ['brilliant-diamond', 'shining-pearl'], 'BD': ['brilliant-diamond'], 'SP': ['shining-pearl']}, nb, ['23'], 'kv')
statics('Gen8/Encounters8a.cs', {'*': ['legends-arceus']}, nl, ['24'], 'pos')
statics('Gen9/Encounters9.cs', {'SV': ['scarlet-violet'], 'SL': ['scarlet-violet'], 'VL': ['scarlet-violet']}, ns, ['25', '26', '27'], 'kv')
statics('Gen9/Encounters9a.cs', {'*': ['legends-za']}, nz, ['30', '31'], 'pos')

def finish(rs):
    out = []
    for place, meth, lo, hi, rate, vgs, ex in rs.values():
        w = dangers(pid, vgs, lo, hi) if False else None
        out.append([place, meth, lo, hi, [[e, None] for e in sorted(ex)] if ex else None, []])
    return sorted(out, key=lambda x: (x[0], x[1]))
os.makedirs('app/enc', exist_ok=True)
for ver, per in rows.items():
    res = {}
    for pid, rs in per.items():
        lst = []
        for place, meth, lo, hi, rate, vgs, ex in rs.values():
            lst.append([place, meth, lo, hi, [[e, None] for e in sorted(ex)] if ex else None, dangers(pid, vgs, lo, hi)])
        res[pid] = sorted(lst, key=lambda x: (x[0], x[1]))
    if ver.startswith('g6:'):
        v = ver[3:]; p = f'app/enc/{v}.json'; cur = json.load(open(p))
        added = 0
        for pid, lst in res.items():
            if pid not in cur: cur[pid] = lst; added += 1
        json.dump(cur, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(v, 'added', added, 'Pokémon')
    else:
        json.dump(res, open(f'app/enc/{ver}.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(ver, len(res), 'Pokémon')
vn = json.load(open('app/enc/versions.json'))
vn.update({'brilliant-diamond': 'Brilliant Diamond', 'shining-pearl': 'Shining Pearl', 'legends-arceus': 'Legends: Arceus',
           'scarlet-violet': 'Scarlet / Violet (+ DLC)', 'legends-za': 'Legends: Z-A'})
json.dump(vn, open('app/enc/versions.json', 'w'))
