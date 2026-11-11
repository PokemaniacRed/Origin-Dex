# Adds per-entry facts used by the detail page: pokemon id (for encounters), catch rate, gender ratio, how it evolves.
import csv, json
D = '/home/claude/data/pk/data/v2/csv/'
rd = lambda f: list(csv.DictReader(open(D + f, encoding='utf-8')))
d = json.load(open('dexdata5.json')); M = d['mons']
sp = {r['id']: r for r in rd('pokemon_species.csv')}
spn = {r['pokemon_species_id']: r['name'] for r in rd('pokemon_species_names.csv') if r['local_language_id'] == '9'}
itemn = {r['item_id']: r['name'] for r in rd('item_names.csv') if r['local_language_id'] == '9'}
moven = {r['move_id']: r['name'] for r in rd('move_names.csv') if r['local_language_id'] == '9'}
locn = {r['location_id']: r['name'] for r in rd('location_names.csv') if r['local_language_id'] == '9'}
trig = {r['id']: r['identifier'] for r in rd('evolution_triggers.csv')}
pid = {}
pk = {r['id']: r for r in rd('pokemon.csv')}
for r in rd('pokemon_forms.csv'):
    p = pk[r['pokemon_id']]; sid = p['species_id']
    k = sid if (r['is_default'] == '1' and p['is_default'] == '1') else f"{sid}-{r['form_identifier']}"
    pid.setdefault(k, r['pokemon_id'])
evo = {}
for r in rd('pokemon_evolution.csv'):
    if r['evolved_species_id'] in evo: continue
    t = trig[r['evolution_trigger_id']]; bits = []
    if t == 'level-up':
        bits.append(f"level {r['minimum_level']}" if r['minimum_level'] else 'level up')
        if r['minimum_happiness']: bits.append('high friendship')
        if r['minimum_affection']: bits.append('high affection')
        if r['minimum_beauty']: bits.append('high Beauty')
        if r['time_of_day']: bits.append(f"at {r['time_of_day']}")
        if r['known_move_id']: bits.append(f"knowing {moven.get(r['known_move_id'], '')}")
        if r['held_item_id']: bits.append(f"holding {itemn.get(r['held_item_id'], '')}")
        if r['location_id']: bits.append(f"at {locn.get(r['location_id'], 'a special place')}")
        if r['gender_id']: bits.append('female only' if r['gender_id'] == '1' else 'male only')
    elif t == 'trade':
        bits.append('trade' + (f" holding {itemn.get(r['held_item_id'], '')}" if r['held_item_id'] else '') +
                    (f" for {spn.get(r['trade_species_id'], '')}" if r['trade_species_id'] else ''))
    elif t == 'use-item': bits.append(itemn.get(r['trigger_item_id'], 'item'))
    else: bits.append(t.replace('-', ' '))
    evo[r['evolved_species_id']] = ', '.join(b for b in bits if b)
for k, m in M.items():
    base = k.split('-')[0] if k.endswith('-fem') else k
    s = sp[k.split('-')[0]]
    m['p'] = int(pid.get(base) or pid.get(k.split('-')[0]))
    m['c'] = int(s['capture_rate']); m['g'] = int(s['gender_rate'])
    if s['evolves_from_species_id']:
        m['ev'] = f"Evolves from {spn[s['evolves_from_species_id']]}: {evo.get(s['id'], '')}".rstrip(': ')
json.dump(d, open('dexdata6.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(M['26-alola'], M['201-b'], M['3-fem'], M['94'])
