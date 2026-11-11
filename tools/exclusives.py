# Version exclusives: what each version of a pair can obtain itself (wild, static, gifts), closed over evolution
# (and breeding back to the base form from Gen 2 on). Anything one version of the pair can't get is the other's exclusive.
import csv, json, re, struct, collections
D = '/home/claude/data/pk/data/v2/csv/'; PK = '/home/claude/pkhex/PKHeX.Core/'; W = PK + 'Resources/legality/wild/'
rd = lambda f: csv.DictReader(open(D + f, encoding='utf-8'))
exec(open('pkhex_enc.py').read().split("DANGER =")[0].split("rd = lambda")[0])
rd = lambda f: csv.DictReader(open(D + f, encoding='utf-8'))
pokemon = {r['id']: r for r in rd('pokemon.csv')}
exec("forms_by_sp = collections.defaultdict(list)\n" + open('pkhex_enc.py').read().split("forms_by_sp = collections.defaultdict(list)\n")[1].split("DANGER =")[0])
ver = {r['id']: r['identifier'] for r in rd('versions.csv')}
slots = {r['id']: r for r in rd('encounter_slots.csv')}; meth = {r['id']: r['identifier'] for r in rd('encounter_methods.csv')}
have = collections.defaultdict(set)
for r in rd('encounters.csv'):
    if meth[slots[r['encounter_slot_id']]['encounter_method_id']] != 'npc-trade': have[ver[r['version_id']]].add(r['pokemon_id'])
def linker(path):
    b = open(path, 'rb').read(); n = struct.unpack_from('<H', b, 2)[0]
    return [b[s:e] for s, e in (struct.unpack_from('<II', b, 4 + i * 4) for i in range(n))]
for v, files in {'x': ['Gen6/encounter_x'], 'y': ['Gen6/encounter_y'], 'omega-ruby': ['Gen6/encounter_or'], 'alpha-sapphire': ['Gen6/encounter_as'],
                 'sun': ['Gen7/encounter_sn'], 'moon': ['Gen7/encounter_mn'], 'ultra-sun': ['Gen7/encounter_us'], 'ultra-moon': ['Gen7/encounter_um'],
                 'lets-go-pikachu': ['Gen7/encounter_gp'], 'lets-go-eevee': ['Gen7/encounter_ge'],
                 'brilliant-diamond': ['Gen8/encounter_bd', 'Gen8/encounter_bd_underground'], 'shining-pearl': ['Gen8/encounter_sp', 'Gen8/encounter_sp_underground']}.items():
    for f in files:
        for a in linker(W + f + '.pkl'):
            for i in range(4, len(a) - 3, 4):
                sp = struct.unpack_from('<H', a, i)[0]
                if sp & 0x3FF: have[v].add(pid_of(sp & 0x3FF, sp >> 11))
TOK = {'X': ['x'], 'Y': ['y'], 'XY': ['x', 'y'], 'OR': ['omega-ruby'], 'AS': ['alpha-sapphire'], 'ORAS': ['omega-ruby', 'alpha-sapphire'], 'AO': ['omega-ruby', 'alpha-sapphire'],
       'SN': ['sun'], 'MN': ['moon'], 'SM': ['sun', 'moon'], 'US': ['ultra-sun'], 'UM': ['ultra-moon'], 'USUM': ['ultra-sun', 'ultra-moon'],
       'GP': ['lets-go-pikachu'], 'GE': ['lets-go-eevee'], 'GG': ['lets-go-pikachu', 'lets-go-eevee'],
       'BD': ['brilliant-diamond'], 'SP': ['shining-pearl'], 'BDSP': ['brilliant-diamond', 'shining-pearl']}
for f in ['Gen6/Encounters6XY.cs', 'Gen6/Encounters6AO.cs', 'Gen7/Encounters7SM.cs', 'Gen7/Encounters7USUM.cs', 'Gen7/Encounters7GG.cs', 'Gen8/Encounters8b.cs']:
    for line in open(PK + 'Legality/Encounters/Data/' + f, encoding='utf-8'):
        m = re.search(r'new\(\s*(\w+)\s*\)', line); sp = re.search(r'Species = (\d+)', line)
        if not (m and sp) or 'Egg' in line or 'Trade' in line: continue
        form = int((re.search(r'Form = (\d+)', line) or [0, 0])[1])
        for v in TOK.get(m.group(1).replace(' ', ''), []): have[v].add(pid_of(int(sp.group(1)), form))
# evolution closure at the form level
sp_ident = {r['id']: r['identifier'] for r in rd('pokemon_species.csv')}
parent = {r['id']: r['evolves_from_species_id'] for r in rd('pokemon_species.csv') if r['evolves_from_species_id']}
children = collections.defaultdict(list)
for c, p in parent.items(): children[p].append(c)
by_ident = {r['identifier']: r['id'] for r in pokemon.values()}
def suffix(pid): p = pokemon[pid]; return p['identifier'][len(sp_ident[p['species_id']]):]
def same_form(sid, suf): return by_ident.get(sp_ident[sid] + suf) or by_ident.get(sp_ident[sid]) or sid
def close(pids, breed):
    out = set(pids); stack = list(pids)
    while stack:
        p = stack.pop(); sid = pokemon[p]['species_id']; suf = suffix(p)
        nxt = [same_form(c, suf) for c in children[sid]]
        if breed and sid in parent: nxt.append(same_form(parent[sid], suf))
        for q in nxt:
            if q and q not in out: out.add(q); stack.append(q)
    return out
PAIRS = {'rby': [('red', 'blue')], 'gsc': [('gold', 'silver')], 'gba-nat': [('ruby', 'sapphire'), ('firered', 'leafgreen')],
         'hgss-johto': [('heartgold', 'soulsilver')], 'ds-nat': [('diamond', 'pearl'), ('heartgold', 'soulsilver')],
         'bw-unova': [('black', 'white')], 'b2w2-unova': [('black-2', 'white-2')], 'g5-nat': [('black', 'white'), ('black-2', 'white-2')],
         'kalos-central': [('x', 'y')], 'kalos-coastal': [('x', 'y')], 'kalos-mountain': [('x', 'y')], 'oras-hoenn': [('omega-ruby', 'alpha-sapphire')],
         'g6-nat': [('x', 'y'), ('omega-ruby', 'alpha-sapphire')], 'usum-alola': [('ultra-sun', 'ultra-moon')],
         'g7-nat': [('sun', 'moon'), ('ultra-sun', 'ultra-moon'), ('lets-go-pikachu', 'lets-go-eevee')],
         'swsh-galar': [('sword', 'shield')], 'swsh-ioa': [('the-isle-of-armor-sword', 'the-isle-of-armor-shield')],
         'swsh-ct': [('the-crown-tundra-sword', 'the-crown-tundra-shield')],
         'bdsp-sinnoh': [('brilliant-diamond', 'shining-pearl')], 'bdsp-nat': [('brilliant-diamond', 'shining-pearl')]}
full = {}
for v in {v for ps in PAIRS.values() for pr in ps for v in pr}:
    full[v] = close(have[v], breed=v not in ('red', 'blue'))
d = json.load(open('dexdata8.json')); M = d['mons']
for x in d['dex']:
    pr = PAIRS.get(x['id'])
    if not pr: continue
    vx = {}
    for e in x['e']:
        k = e[1]
        if k.startswith('t:'): continue
        p = str(M[k]['p']); tags = []
        for a, b in pr:
            if p in full[a] and p not in full[b]: tags.append(a)
            if p in full[b] and p not in full[a]: tags.append(b)
        if tags: vx[k] = tags
    x['vx'] = vx
    print(x['id'], len(vx), sorted({M[k]['n'] + (' ' + M[k]['f'] if M[k]['f'] and not k.endswith('fem') else '') for k, t in vx.items() if t[0] == pr[0][0]})[:14])
json.dump(d, open('dexdata9.json', 'w'), ensure_ascii=False, separators=(',', ':'))
