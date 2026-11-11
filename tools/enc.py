# Per-version encounter files for the detail page: where, how, levels, chance, conditions, and
# warnings about moves a wild Pokémon at those levels can use to end the encounter.
import csv, json, os, collections
D = '/home/claude/data/pk/data/v2/csv/'
rd = lambda f: csv.DictReader(open(D + f, encoding='utf-8'))
ver = {r['id']: r for r in rd('versions.csv')}
vname = {r['version_id']: r['name'] for r in rd('version_names.csv') if r['local_language_id'] == '9'}
slots = {r['id']: r for r in rd('encounter_slots.csv')}
meth = {r['id']: r['identifier'] for r in rd('encounter_methods.csv')}
mprose = {r['encounter_method_id']: r['name'] for r in rd('encounter_method_prose.csv') if r['local_language_id'] == '9'}
areas = {r['id']: r for r in rd('location_areas.csv')}
aprose = {r['location_area_id']: r['name'] for r in rd('location_area_prose.csv') if r['local_language_id'] == '9'}
lname = {r['location_id']: r['name'] for r in rd('location_names.csv') if r['local_language_id'] == '9'}
cval = {r['id']: r['identifier'] for r in rd('encounter_condition_values.csv')}
cvprose = {r['encounter_condition_value_id']: r['name'] for r in rd('encounter_condition_value_prose.csv') if r['local_language_id'] == '9'}
cond = collections.defaultdict(list)
for r in rd('encounter_condition_value_map.csv'): cond[r['encounter_id']].append(r['encounter_condition_value_id'])
pokemon = {r['id']: r for r in rd('pokemon.csv')}

DANGER = {'18': 'Whirlwind', '46': 'Roar', '100': 'Teleport', '120': 'Self-Destruct', '153': 'Explosion', '194': 'Destiny Bond',
          '195': 'Perish Song', '262': 'Memento', '361': 'Healing Wish', '461': 'Lunar Dance', '509': 'Circle Throw',
          '515': 'Final Gambit', '525': 'Dragon Tail', '802': 'Misty Explosion'}
learn = collections.defaultdict(list)   # (pid, vg) -> [(level, order, move)]
for r in rd('pokemon_moves.csv'):
    if r['pokemon_move_method_id'] == '1':
        learn[(r['pokemon_id'], r['version_group_id'])].append((int(r['level']), int(r['order'] or 0), r['move_id']))
for k in learn: learn[k].sort()
def last4(pid, vg, lvl):
    ls = learn.get((pid, vg)) or learn.get((pokemon[pid]['species_id'], vg)) or []
    seen = []
    for l, o, m in ls:
        if l > lvl: break
        if m in seen: seen.remove(m)
        seen.append(m)
    return set(seen[-4:])
def dangers(pid, vg, lo, hi):
    ms = set()
    for L in range(lo, hi + 1): ms |= last4(pid, vg, L)
    return sorted({DANGER[m] for m in ms if m in DANGER})

ONE_TIME = {'gift', 'gift-egg', 'static', 'npc-trade', 'roaming-grass', 'roaming-water', 'island-scan', 'devon-scope',
            'squirt-bottle', 'wailmer-pail', 'pokeflute', 'snag', 'snag-rematch', 'colosseum-bonus-disc-us', 'colosseum-bonus-disc-jpn',
            'pokemon-channel-pal', 'pokemon-ranger', 'pokemon-battle-revolution', 'new-york-pokecenter-wish-eggs', 'max-raid', 'dynamax-adventure'}
CONDX = {'swarm-no', 'radar-off', 'slot2-none', 'radio-off', 'story-progress-none', 'other-none', 'item-none', 'weather-normal'}
groups = collections.defaultdict(lambda: dict(lo=999, hi=0))
SHORTM = {'walk': 'Grass / cave', 'surf': 'Surfing', 'old-rod': 'Old Rod', 'good-rod': 'Good Rod', 'super-rod': 'Super Rod', 'gift': 'Gift',
          'gift-egg': 'Gift egg', 'static': 'One-time encounter', 'npc-trade': 'In-game trade', 'roaming-grass': 'Roaming (land)',
          'roaming-water': 'Roaming (water)', 'dark-grass': 'Dark grass', 'max-raid': 'Max Raid den', 'dynamax-adventure': 'Dynamax Adventure',
          'sos': 'SOS call', 'hidden-grotto': 'Hidden Grotto', 'honey-tree': 'Honey tree', 'pokespot': 'Poké Spot', 'snag': 'Snag (Shadow)',
          'overworld': 'Overworld', 'overworld-water': 'Overworld (water)', 'overworld-flying': 'Overworld (flying)', 'wanderer': 'Wanderer'}
def short(c):
    i = cval[c]; p = cvprose.get(c, '')
    if p and len(p) <= 32: return p
    for pre, rep in (('time-', ''), ('season-', ''), ('weather-', ''), ('story-progress-', 'After: '), ('other-', ''), ('item-', 'Needs '), ('trade-', 'Trade for ')):
        if i.startswith(pre): i = rep + i[len(pre):]; break
    return i.replace('-', ' ').capitalize()
for r in rd('encounters.csv'):
    s = slots[r['encounter_slot_id']]; m = meth[s['encounter_method_id']]
    a = areas[r['location_area_id']]
    place = lname.get(a['location_id'], '?'); sub = aprose.get(a['id'], ''); ident = a['identifier'] or ''
    if sub and place in sub: place = sub
    elif ident and ident != 'area': place = f"{place} · {ident.replace('-', ' ').upper() if len(ident) <= 4 else ident.replace('-', ' ').title()}"
    cs = ', '.join(sorted(short(c) for c in cond[r['id']] if cval[c] not in CONDX))
    k = (r['version_id'], r['pokemon_id'], place, m)
    g = groups[k]; g['lo'] = min(g['lo'], int(r['min_level'])); g['hi'] = max(g['hi'], int(r['max_level']))
    g.setdefault('c', collections.Counter())[cs] += int(s['rarity'] or 0); g['vg'] = ver[r['version_id']]['version_group_id']
out = collections.defaultdict(lambda: collections.defaultdict(list))
for (vid, pid, place, m), g in groups.items():
    w = dangers(pid, g['vg'], g['lo'], g['hi'])
    if m.startswith('roaming'): w = ['Roams (flees)'] + w
    if 'Safari' in place or 'Great Marsh' in place or 'Safari' in m: w = ['Safari (may flee)'] + w
    one = m in ONE_TIME
    conds = sorted(g['c'].items(), key=lambda x: -x[1])
    if len(conds) == 1 and not conds[0][0]: cl = None if one else min(100, conds[0][1])
    else: cl = [[c or 'Otherwise', None if one else min(100, r)] for c, r in conds]
    out[ver[vid]['identifier']][pid].append([place, SHORTM.get(m, m.replace('-', ' ').capitalize()), g['lo'], g['hi'], cl, w])
os.makedirs('app/enc', exist_ok=True); tot = 0
for v, per in out.items():
    for pid in per: per[pid].sort(key=lambda x: (x[0], x[1]))
    s = json.dumps(per, ensure_ascii=False, separators=(',', ':')); tot += len(s)
    open(f'app/enc/{v}.json', 'w').write(s)
json.dump({v: vname[k] for k, r in ver.items() for v in [r['identifier']]}, open('app/enc/versions.json', 'w'))
print('versions', len(out), 'bytes', tot)
