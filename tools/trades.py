# In-game trades / NPC-OT gifts (Trades boxes) and own-OT notes for event-only Pokémon.
# Gen 1-3 trades come from the pret disassemblies; Gen 4+ from Serebii/Bulbapedia.
import json, csv
d = json.load(open('dexdata4.json')); M = d['mons']; dx = {x['id']: x for x in d['dex']}
nm = {}
for r in csv.DictReader(open('data/pk/data/v2/csv/pokemon_species_names.csv', encoding='utf-8')):
    if r['local_language_id'] == '9': nm[r['name'].lower().replace('’', "'")] = r['pokemon_species_id']
def key(sp, form=''):
    sid = nm[sp.lower()]
    f = form.lower()
    for reg in ('alola', 'galar', 'hisui', 'paldea'):
        if reg[:4] in f: return f"{sid}-{reg}" if reg != 'paldea' or sid != '128' else '128-paldea-combat-breed'
    if 'blue-striped' in f: return '550-blue-striped'
    if 'east' in f: return '422-east'
    if 'eternal' in f: return '670-eternal'
    return sid

# (version label, species, form, nickname, OT, requested, kind)
T = {
 'rb':  [('Red/Blue',s,'',n,'',f,'trade') for s,n,f in [('Mr. Mime','MARCEL','Abra'),('Nidoran♀','SPOT','Nidoran♂'),('Nidorina','TERRY','Nidorino'),
         ('Farfetch\'d','DUX','Spearow'),('Jynx','LOLA','Poliwhirl'),('Lickitung','MARC','Slowbro'),('Seel','SAILOR','Ponyta'),
         ('Electrode','DORIS','Raichu'),('Tangela','CRINKLES','Venonat')]],
 'y':   [('Yellow',s,'',n,'',f,'trade') for s,n,f in [('Mr. Mime','MILES','Clefairy'),('Machoke','RICKY','Cubone'),('Dugtrio','GURIO','Lickitung'),
         ('Parasect','SPIKE','Tangela'),('Muk','STICKY','Kangaskhan'),('Rhydon','BUFFY','Golduck'),('Dewgong','CEZANNE','Growlithe')]],
 'gs':  [('Gold/Silver',s,'',n,o,f,'trade') for s,n,o,f in [('Onix','ROCKY','KYLE','Bellsprout'),('Machop','MUSCLE','MIKE','Drowzee'),('Voltorb','VOLTY','TIM','Krabby'),
         ('Rapidash','RUNNY','CHRIS','Gloom'),('Rhydon','DON','EMY','Dragonair'),('Aerodactyl','AEROY','KIM','Chansey')]],
 'c':   [('Crystal',s,'',n,o,f,'trade') for s,n,o,f in [('Onix','ROCKY','KYLE','Bellsprout'),('Machop','MUSCLE','MIKE','Abra'),('Voltorb','VOLTY','TIM','Krabby'),
         ('Dodrio','DORIS','EMY','Dragonair'),('Xatu','PAUL','CHRIS','Haunter'),('Aerodactyl','AEROY','KIM','Chansey'),('Magneton','MAGGIE','FOREST','Dugtrio')]],
 'gscgift': [('Gold/Silver/Crystal','Spearow','','KENYA','RANDY','','gift'),('Gold/Silver/Crystal','Shuckle','','SHUCKIE','MANIA','','gift')],
 'rs':  [('Ruby/Sapphire',s,'',n,'',f,'trade') for s,n,f in [('Makuhita','MAKIT','Slakoth'),('Skitty','SKITIT','Pikachu'),('Corsola','COROSO','Bellossom')]],
 'e':   [('Emerald',s,'',n,o,f,'trade') for s,n,o,f in [('Seedot','DOTS','KOBE','Ralts'),('Plusle','PLUSES','ROMAN','Volbeat'),('Horsea','SEASOR','SKYLAR','Bagon'),('Meowth','MEOWOW','ISIS','Skitty')]],
 'frlg':[(v,s,'',n,'',f,'trade') for v,s,n,f in [('FireRed/LeafGreen','Mr. Mime','MIMIEN','Abra'),('FireRed/LeafGreen','Jynx','ZYNX','Poliwhirl'),
         ('FireRed','Nidoran♀','MS. NIDO','Nidoran♂'),('LeafGreen','Nidoran♂','MR. NIDO','Nidoran♀'),('FireRed/LeafGreen','Farfetch\'d','CH\'DING','Spearow'),
         ('FireRed','Nidorina','NINA','Nidorino'),('LeafGreen','Nidorino','NINO','Nidorina'),('FireRed/LeafGreen','Lickitung','MARC','Golduck / Slowbro'),
         ('FireRed/LeafGreen','Electrode','ESPHERE','Raichu'),('FireRed/LeafGreen','Tangela','TANGENY','Venonat'),('FireRed/LeafGreen','Seel','SEELOR','Ponyta')]],
}
SIN4 = [('Abra','Kazza','Hilary','Machop'),('Chatot','Charap','Norton','Buizel'),('Haunter','Gaspar','Mindy','Medicham'),('Magikarp','Foppa','Meister','Finneon')]
T['pt'] = [('Platinum',s,'',n,o,f,'trade') for s,n,o,f in SIN4]
T['dppt'] = [('Diamond/Pearl/Platinum',s,'',n,o,f,'trade') for s,n,o,f in SIN4]
T['bdsp'] = [('BD/SP',s,'',n,o,f,'trade') for s,n,o,f in SIN4]
T['hgss'] = [('HeartGold/SoulSilver',s,'',n,o,f,k) for s,n,o,f,k in [('Onix','Rocky','Rudy','Bellsprout','trade'),('Machop','Muscle','Jose','Drowzee','trade'),
   ('Voltorb','Billy','Richard','Krabby','trade'),('Dodrio','Doris','Ayana','Dragonair','trade'),('Magneton','Maggie','Lorenzo','Dugtrio','trade'),
   ('Xatu','Paul','Mondo','Haunter','trade'),('Pikachu','Volty','Surge','Pikachu','trade'),('Beldum','Iron','Steven','Forretress','trade'),
   ('Rhyhorn','Hornlette','Brock','Bonsly','trade'),('Steelix','Rusty','Jasmine','any Pokémon','trade'),('Spearow','Kenya','Webster','','gift'),('Shuckle','Shuckie','Kirk','','gift')]]
T['bw'] = [(v,s,fm,n,o,f,'trade') for v,s,fm,n,o,f in [('Black','Petilil','','Lillil','Dye','Cottonee'),('White','Cottonee','','Fluffee','Dye','Petilil'),
   ('Black','Basculin','Red-Striped','Redeye','Kyle','Minccino'),('White','Basculin','Blue-Striped','Blueeye','Kyle','Minccino'),
   ('Black/White','Emolga','','Minipete','Manny','Boldore'),('Black/White','Rotom','','Eeks','Lillian','Ditto'),('Black/White','Munchlax','','Gorge','Ander','Cinccino')]]
T['b2w2'] = [(v,s,fm,n,o,f,k) for v,s,fm,n,o,f,k in [('Black 2','Petilil','','Petulia','Calla','Cottonee','trade'),('White 2','Cottonee','','Fluffee','Cotton','Petilil','trade'),
   ('B2/W2','Gigalith','','Gigalith','Manny','Emolga','trade'),('B2/W2','Tangrowth','','Tangles','Slick','Mantine','trade'),('B2/W2','Rotom','','Bucky','Lillian','Ditto','trade'),
   ('B2/W2','Ambipom','','Ambidexter','Diana','Excadrill','trade'),('B2/W2','Alakazam','','Beardy','Diana','Hippowdon','trade'),('B2/W2','Zorua','','','N','','gift')]]
T['b2w2'] += [('B2/W2 · Yancy',s,fm,'','Yancy','any Pokémon','trade') for s,fm in [('Meowth',''),('Wobbuffet',''),('Ralts',''),('Shieldon',''),('Rhyhorn',''),('Shellos','West Sea'),
   ('Mawile',''),('Spiritomb',''),('Snorlax',''),('Teddiursa',''),('Spinda',''),('Togepi','')]]
T['b2w2'] += [('B2/W2 · Curtis',s,fm,'','Curtis','any Pokémon','trade') for s,fm in [('Mankey',''),('Wobbuffet',''),('Ralts',''),('Cranidos',''),('Rhyhorn',''),('Shellos','East Sea'),
   ('Sableye',''),('Spiritomb',''),('Snorlax',''),('Phanpy',''),('Spinda',''),('Togepi','')]]
T['xy'] = [('X/Y',s,'',n,o,f,'trade') for s,n,o,f in [('Farfetch\'d','Quacklin\'','Cliff','Bunnelby'),('Steelix','Thumper','Farris','Luvdisc'),('Bisharp','Pierce','Punky','Jigglypuff'),
   ('Chespin','Chester','Shauna','any Pokémon'),('Fennekin','Kinniekins','Shauna','any Pokémon'),('Froakie','Froabble','Shauna','any Pokémon'),
   ('Ralts','Ralts','Diantha','any Pokémon'),('Magikarp','Carpe Diem','Caveat','Gyarados'),('Eevee','Stevie','Elena','any Pokémon')]]
T['oras'] = [('OR/AS',s,'',n,o,f,'trade') for s,n,o,f in [('Makuhita','Makit','Darrell','Slakoth'),('Skitty','Skitit','Elyssa','Spinda'),('Corsola','Coroso','Lane','Bellossom')]]
T['sm'] = [('Sun/Moon',s,fm,n,o,f,'trade') for s,fm,n,o,f in [('Machop','','Macho','Hila','Spearow'),('Bounsweet','','Bouncee','Kihei','Lillipup'),('Poliwhirl','','Whirly','Laule\'a','Zubat'),
   ('Happiny','','Happini','Momoe','Pancham'),('Golem','Alolan','Veler','Sill','Haunter'),('Steenee','','Stena','Kumu','Granbull'),('Talonflame','','Talo','Anga','Bewear')]]
T['usum'] = [('US/UM',s,fm,n,o,f,'trade') for s,fm,n,o,f in [('Hawlucha','','Cha','Hila','Spearow'),('Noibat','','Noinoi','Kihei','Lillipup'),('Barboach','','Babo','Yuichi','Tentacool'),
   ('Arbok','','Arbo','Miyo','Trumbeak'),('Trevenant','','Tumptump','Sill','Phantump'),('Shellos','West Sea','Solle','Kumu','Granbull'),('Tauros','','Professor','Anga','Bewear')]]
T['swsh'] = [(v,s,fm,n,o,f,'trade') for v,s,fm,n,o,f in [('Sword/Shield','Skwovet','','Cheekers','Haley','Bunnelby'),('Sword/Shield','Meowth','','Cash','Mattia','Galarian Meowth'),
   ('Sword/Shield','Cottonee','','Candyfloss','Grazia','Minccino'),('Sword/Shield','Togepi','','Snips','Holly','Toxel'),('Sword','Hatenna','','Fringe','Romeo','Maractus'),
   ('Shield','Impidimp','','Peepers','Romeo','Maractus'),('Sword/Shield','Yamask','','Masky','Eve','Galarian Yamask'),('Sword','Throh','','Reddos','Grimm','Vanillish'),
   ('Shield','Sawk','','Blubop','Grimm','Vanillish'),('Sword/Shield','Mr. Mime','','Mymo','Edmund','Obstagoon'),('Sword/Shield','Duraludon','','Linear','Kapoor','Frosmoth')]]
T['ioa'] = [(v,s,fm,'','Regina',f,'trade') for v,s,fm,f in [('Sword/Shield','Meowth','','Galarian Meowth'),('Shield','Ponyta','','Galarian Ponyta'),('Sword','Farfetch\'d','','Galarian Farfetch\'d'),
   ('Sword/Shield','Exeggutor','Alolan','Exeggutor'),('Sword/Shield','Marowak','Alolan','Marowak'),('Sword/Shield','Weezing','','Galarian Weezing'),('Sword/Shield','Mr. Mime','','Galarian Mr. Mime'),
   ('Shield','Corsola','','Galarian Corsola'),('Sword/Shield','Zigzagoon','','Galarian Zigzagoon'),('Sword','Darumaka','','Galarian Darumaka'),('Sword/Shield','Stunfisk','','Galarian Stunfisk')]]
T['sv'] = [('Scarlet/Violet',s,fm,n,o,f,'trade') for s,fm,n,o,f in [('Snom','','Snowsalot','Glen','Flabébé'),('Wooper','','Manchester','Sue','Paldean Wooper'),('Gengar','','Hauntikins','Blossom','Pincurchin')]]
T['club'] = [('Indigo Disk · League Club',s,fm,'',o,'any Pokémon','trade') for s,fm,o in [('Magby','','Crispin'),('Dudunsparce','','Larry'),('Wooper','Paldean','Rika'),('Pawmo','','Clavell'),
   ('Cetoddle','','Grusha'),('Veluza','','Kofu'),('Arctibax','','Hassel'),('Combee','','Katy'),('Duraludon','','Drayton'),('Meditite','','Dendra'),('Sunflora','','Brassius'),
   ('Mareanie','','Miriam'),('Magnemite','','Iono'),('Skarmory','','Amarys'),('Glimmet','','Geeta'),('Tinkatuff','','Poppy'),('Greavard','','Ryme'),('Gimmighoul','','Raifort'),
   ('Flittle','','Tulip'),('Hattrem','','Saguaro'),('Meowth','Alolan','Salvatore'),('Blitzle','','Cyrano'),('Snubbull','','Lacey'),('Rockruff','','Tyme'),('Gulpin','','Jacq'),
   ('Tauros','Paldean','Nemona'),('Skwovet','','Arven'),('Eevee','','Penny'),('Poltchageist','','Carmine'),('Applin','','Kieran')]]
T['za'] = [('Legends: Z-A',s,fm,n,o,f,k) for s,fm,n,o,f,k in [('Heracross','','Bois','Tracie','Pikachu','trade'),('Riolu','','Riolouie','Bond','Abra','trade'),
   ('Slowpoke','Galarian','Spicy','Quille','Slowpoke','trade'),('Raichu','Alolan','Floffy','Griddella','Raichu','trade'),('Stunfisk','Galarian','','Terri','','gift'),
   ('Lucario','','','Korrina','','gift'),('Floette','Eternal Flower','','AZ','','gift'),('Gimmighoul','','Chestly','Thelo','','gift'),('Magearna','','','Jett','','gift')]]
T['zamd'] = [('Mega Dimension','Porygon2','','Alias','Trian','Porygon','trade')]

KALOS = ['kalos-central','kalos-coastal','kalos-mountain']
def kalos_home(sp):
    sid = int(nm[sp.lower()])
    return next((k for k in KALOS if any(int(e[1].split('-')[0]) == sid for e in dx[k]['e'])), 'kalos-central')
PLAN = {'rby':['rb','y'], 'gsc':['gs','c','gscgift'], 'e-hoenn':['e'], 'gba-nat':['rs','e','frlg'], 'pt-sinnoh':['pt'], 'hgss-johto':['hgss'],
        'ds-nat':['dppt','hgss'], 'bw-unova':['bw'], 'b2w2-unova':['b2w2'], 'g5-nat':['bw','b2w2'], 'oras-hoenn':['oras'], 'g6-nat':['xy','oras'],
        'usum-alola':['usum'], 'g7-nat':['sm','usum'], 'swsh-galar':['swsh'], 'swsh-ioa':['ioa'], 'bdsp-sinnoh':['bdsp'], 'bdsp-nat':['bdsp'],
        'sv-paldea':['sv'], 'sv-blueberry':['club'], 'za-lumiose':['za'], 'za-hyperspace':['zamd']}
for t in T['xy']: PLAN.setdefault(kalos_home(t[1]), [])
xy_by = {}
for t in T['xy']: xy_by.setdefault(kalos_home(t[1]), []).append(t)

def entries(lst, tag):
    out = []
    for i, (v, s, fm, n, o, f, kind) in enumerate(lst):
        ref = key(s, fm); sid = int(ref.split('-')[0])
        who = f"“{n}”" if n else f"OT {o}"
        note = f"{v} · " + (f"for {f}" if f else 'gift') + (f" · OT {o}" if n and o else '')
        out.append([sid, f"t:{tag}:{i}", note, 0, ref, who, kind])
    return out

for did, tags in PLAN.items():
    x = dx[did]; tr = []
    for tg in tags: tr += entries(T[tg], tg)
    if did in xy_by: tr += entries(xy_by[did], 'xy-' + did)
    x['ts'] = len(x['e']); x['e'] += tr

# Own-OT notes for Pokémon that can't simply be caught (shown on the cell; 'ev' = needs an event copy)
EV = {
 'rby': {151: ('own', 'Own OT: Mew glitch')},
 'gsc': {151: ('own', 'Own OT: Mew glitch in RBY, trade over, send from GSC'), 251: ('own', 'Own OT: Crystal GS Ball (Ilex Forest)')},
 'e-hoenn': {385: ('ev', 'Wishmaker Jirachi (OT WISHMKR)'), 386: ('own', 'Own OT: Aurora Ticket, Birth Island (old event)')},
 'gba-nat': {151: ('own', 'Own OT: Old Sea Map, Faraway Island (old JP event)'), 251: ('ev', 'HOME gift Celebi, Gen 3 origin (OT HOME)'),
             385: ('ev', 'Wishmaker Jirachi (OT WISHMKR)'), 386: ('own', 'Own OT: Aurora Ticket, Birth Island (old event)')},
 'pt-sinnoh': {490: ('own', 'Own OT: hatch the Pokémon Ranger Manaphy Egg')},
 'hgss-johto': {151: ('ev', 'Event only (Gen 4 event Mew)'), 251: ('ev', 'Event only (Gen 4 event Celebi)')},
}
G4 = {151: ('ev', 'Event only (Gen 4 event Mew)'), 251: ('ev', 'Event only (Gen 4 event Celebi)'), 385: ('ev', 'Event only (Gen 4 event Jirachi)'),
      386: ('ev', 'Event only (Gen 4 event Deoxys)'), 489: ('own', 'Own OT: breed Manaphy with Ditto'), 490: ('own', 'Own OT: hatch the Pokémon Ranger Manaphy Egg'),
      491: ('own', 'Own OT: Member Card, Newmoon Island (old event)'), 492: ('own', 'Own OT: Oak’s Letter, Flower Paradise (old event)'), 493: ('ev', 'Event only (Gen 4 event Arceus)')}
EV['ds-nat'] = G4
def later(gen, extra):
    base = {s: ('ev', f'Event only (Gen {gen} event)') for s in (151, 251, 385, 386, 490, 491, 492, 493, 494, 647, 648, 649, 719, 720, 721, 801, 802, 807)}
    base[489] = ('own', f'Own OT: breed Manaphy with Ditto in a Gen {gen} game')
    base.update(extra); return base
EV['bw-unova'] = {494: ('own', 'Own OT: Liberty Pass, Liberty Garden (old event)'), 647: ('ev', 'Event only (Gen 5 event)'), 648: ('ev', 'Event only (Gen 5 event)'), 649: ('ev', 'Event only (Gen 5 event)')}
EV['b2w2-unova'] = {s: ('ev', 'Event only (Gen 5 event)') for s in (494, 647, 648, 649)}
EV['g5-nat'] = later(5, {494: ('own', 'Own OT: Liberty Pass, Liberty Garden (Black/White, old event)')})
EV['kalos-central'] = {s: ('ev', 'Event only (Gen 6 event)') for s in (719, 720, 721)}
EV['oras-hoenn'] = {385: ('ev', 'Event only (Gen 6 event)'), 386: ('own', 'Own OT: Delta Episode, Sky Pillar')}
EV['g6-nat'] = later(6, {386: ('own', 'Own OT: Delta Episode, Sky Pillar (OR/AS)')})
EV['usum-alola'] = {801: ('ev', 'QR-code / event Magearna'), 802: ('ev', 'Event only (Gen 7 event)'), 807: ('ev', 'Event only (Gen 7 event)')}
EV['g7-nat'] = later(7, {151: ('own', 'Own OT: Poké Ball Plus Mew (Let’s Go)'), 801: ('ev', 'QR-code / event Magearna'),
                         808: ('own', 'Own OT: Pokémon GO Mystery Box (GO mark)'), 809: ('own', 'Own OT: evolve Meltan in Pokémon GO')})
for did, notes in EV.items():
    x = dx[did]
    for e in x['e'][:x['fs']]:
        sid = int(e[1].split('-')[0])
        if sid in notes:
            kind, txt = notes[sid]
            while len(e) < 4: e.append(0)
            e[2] = txt; e.append(None); e.append(None); e.append('event' if kind == 'ev' else 'special')
json.dump(d, open('dexdata5.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for did in PLAN: print(did, len(dx[did]['e']) - dx[did]['ts'], 'trades')
for k in [k for x in d['dex'] for k in [e[4] for e in x['e'] if len(e) > 4 and e[4]] if k not in M]: print('MISSING', k)
