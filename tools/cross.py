# Cross-generation evolutions: per origin, evolved forms that origin's own games never had,
# reachable by moving a pre-evolution forward and evolving it later.
import json
d = json.load(open('dexdata2.json')); M = d['mons']
dx = {x['id']: x for x in d['dex']}
def species_in(*ids): return {int(k.split('-')[0]) for i in ids for n, k in dx[i]['e']}
ALL_BUT_ZA = {'rby','gsc','g3','g4','g5','g6','g7','lgpe','galar','bdsp','hisui','paldea'}
VENUE = {  # where the evolution happens -> which origins can get there
  'any':  ('any later game', ALL_BUT_ZA),
  'usum': ('Ultra Sun / Ultra Moon', {'rby','gsc','g3','g4','g5','g6','g7'}),
  'swsh': ('Sword / Shield', ALL_BUT_ZA),
  'pla':  ('Legends: Arceus', ALL_BUT_ZA),
  'sv':   ('Scarlet / Violet', ALL_BUT_ZA),
}
ORIG = [  # id, name, sub, species available, regional forms native there
  ('rby','Kanto VC','Red · Blue · Yellow — Game Boy mark', set(range(1,152)), set()),
  ('gsc','Johto VC','Gold · Silver · Crystal — Game Boy mark', set(range(1,252)), set()),
  ('g3','Gen 3','Ruby through XD — no mark', set(range(1,387)), set()),
  ('g4','Gen 4','Diamond through SoulSilver — no mark', set(range(1,494)), set()),
  ('g5','Gen 5','Black through White 2 — no mark', set(range(1,650)), set()),
  ('g6','Gen 6','X through Alpha Sapphire — Pentagon mark', set(range(1,722)), set()),
  ('g7','Gen 7','Sun through Ultra Moon — Clover mark', set(range(1,808)), {'alola'}),
  ('lgpe',"Let's Go","Let's Go Pikachu · Eevee — Let's Go mark", set(range(1,152)) | {808,809}, {'alola'}),
  ('galar','Galar','Sword · Shield — Galar mark', species_in('swsh-galar','swsh-ioa','swsh-ct'), {'galar'}),
  ('bdsp','BDSP','Brilliant Diamond · Shining Pearl — BDSP mark', set(range(1,494)), set()),
  ('hisui','Hisui','Legends: Arceus — Hisui mark', species_in('pla-hisui'), {'hisui'}),
  ('paldea','Paldea','Scarlet · Violet — Paldea mark', species_in('sv-paldea','sv-kitakami','sv-blueberry'), {'paldea'}),
  ('za','Lumiose','Legends: Z-A', species_in('za-lumiose','za-hyperspace'), set()),
]
E = []  # target key, pre-evolution species, venue
for t, pre in [(169,[41,42]),(182,[43,44]),(186,[60,61]),(199,[79]),(208,[95]),(212,[123]),(230,[116,117]),
               (233,[137]),(196,[133]),(197,[133]),(242,[113]),
               (424,[190]),(429,[200]),(430,[198]),(461,[215]),(462,[81,82]),(463,[108]),(464,[111,112]),(465,[114]),
               (466,[125]),(467,[126]),(468,[175,176]),(469,[193]),(470,[133]),(471,[133]),(472,[207]),(473,[220,221]),
               (474,[137,233]),(475,[280,281]),(476,[299]),(477,[355,356]),(478,[361]),(407,[315]),(700,[133])]:
    E.append((str(t), pre, 'any'))
E += [('26-alola',[25,172],'usum'),('103-alola',[102],'usum'),('105-alola',[104],'usum'),
      ('122-galar',[439],'swsh'),('866',[439],'swsh'),
      ('157-hisui',[155,156],'pla'),('503-hisui',[501,502],'pla'),('724-hisui',[722,723],'pla'),('549-hisui',[548],'pla'),
      ('628-hisui',[627],'pla'),('705-hisui',[704],'pla'),('706-hisui',[704],'pla'),('713-hisui',[712],'pla'),
      ('899',[234],'pla'),('900',[123],'pla'),('901',[216,217],'pla'),
      ('979',[56,57],'sv'),('981',[203],'sv'),('982',[206],'sv'),('982-three-segment',[206],'sv'),('983',[624,625],'sv'),
      ('1011',[840],'sv'),('1019',[840],'sv'),('1018',[884],'sv')]
REG = lambda k: next((r for r in ('alola','galar','hisui','paldea') if k.endswith(r)), '')
name = lambda s: M[str(s)]['n']
out = []
for oid, oname, osub, avail, regs in ORIG:
    ents = []
    for key, pre, v in E:
        sid = int(key.split('-')[0]); r = REG(key)
        have = [p for p in pre if p in avail]
        if not have: continue
        native = (r in regs) if r else (sid in avail)
        if native: continue
        vname, ok = VENUE[v]
        wait = oid not in ok
        note = f"from {name(have[0])}" + (" · no route yet" if wait else f" · evolve in {vname}")
        ents.append([sid, key, note, int(wait)])
    ents.sort(key=lambda x: (x[0], x[1]))
    out.append(dict(id='x-' + oid, gen=0, group='Cross-gen evolutions', name=oname, sub=osub, nat=False,
                    done=False, cross=True, e=ents))
    print(f"{oid:7} {len(ents):3} rows, {sum(e[3] for e in ents)} waiting")
d['dex'] += out
json.dump(d, open('dexdata3.json','w'), ensure_ascii=False, separators=(',',':'))
