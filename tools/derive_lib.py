"""Shared helpers: work out the per-box icons/tags for a dex from the per-version encounter files."""
import json, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = 'gz2swqfjrhkytuxcdvaop'
G7 = {'sun', 'moon', 'ultra-sun', 'ultra-moon'}
_enc = {}
def enc(v):
    if v not in _enc:
        p = os.path.join(ROOT, 'static', 'enc', v + '.json')
        _enc[v] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    return _enc[v]

def letter(meth, rate, g7=False):
    m = meth.lower()
    if g7 and 'bubbling' in m: return 'fc' if 'sos' in m else 'f'
    cond = ' '.join(c for c, _ in rate).lower() if isinstance(rate, list) else ''
    if 'shadow' in m or 'snag' in m: return 'a'
    if 'trade' in m: return ''
    if 'gift' in m or 'bonus disc' in m or 'channel' in m or 'island scan' in m and False: return 'p'
    if 'roaming' in m: return 'v'
    if 'sos' in m: return 'c'
    if 'radar' in m or ('radar' in cond and isinstance(rate, list) and all('radar' in c.lower() for c, _ in rate)): return 'z'
    if 'dark grass' in m or 'double' in m: return '2'
    if 'shaking' in m or 'rustling' in m: return 's'
    if 'bubbling' in m or 'rippling' in m or 'spot' in m and 'fish' in m: return 'j' if ('fish' in m or 'rod' in m) else 'q'
    if 'rod' in m or 'fish' in m: return 'f'
    if 'surf' in m or 'seaweed' in m or 'diving' in m: return 'w'
    if 'rock smash' in m or 'rock-smash' in m: return 'r'
    if 'headbutt' in m or 'tree' in m or 'honey' in m: return 'h'
    if 'dust' in m: return 'k'
    if 'shadow' in m or 'bridge' in m: return 'y'
    if 'grotto' in m: return 't'
    if 'one-time' in m or 'devon' in m or 'pokeflute' in m or 'squirt' in m or 'scan' in m or 'wormhole' in m or 'static' in m: return 'o'
    if 'grass' in m or 'cave' in m or 'walk' in m or 'poké spot' in m: return 'g'
    return 'g'

def method_flags(D, keys, vers, old=None):
    """keys -> letters. Wild/gift letters from the encounter files; e/b/n worked out from evolution lines."""
    M = D['mons']; byname = {}
    for k, m in M.items(): byname.setdefault((m['n'], m['f']), k)
    got = {}
    for k in keys:
        if k.startswith('t:'): continue
        p = str(M[k]['p']); s = set()
        for v in vers:
            for r in enc(v).get(p, []):
                s.update(letter(r[1], r[4], v in G7))
        got[k] = ''.join(c for c in ORDER if c in s)
    parent = {}
    for k in keys:
        if k.startswith('t:'): continue
        ev = M[k].get('ev') or ''
        mm = re.match(r'Evolves from (Type: Null|[^:]+):', ev)
        if mm:
            nm = mm.group(1).strip(); base = k.split('-')[0]
            suf = k[len(base):]
            cand = [x for x, m in M.items() if m['n'] == nm and '-' not in x]
            if cand: parent[k] = cand[0] + suf if suf and cand[0] + suf in M and suf not in ('-fem',) else cand[0]
    def obtainable(k, seen=()):
        if got.get(k) or (k in M and any(enc(v).get(str(M[k]['p'])) for v in vers)): return True
        p = parent.get(k)
        return bool(p) and p not in seen and obtainable(p, seen + (k,))
    kids = collections.defaultdict(list)
    for k, p in parent.items(): kids[p].append(k)
    out = {}
    for k in keys:
        if k.startswith('t:'): continue
        if got[k]: out[k] = got[k]; continue
        if k in parent and obtainable(parent[k]): out[k] = 'e'
        elif any(got.get(c) or (c in parent and False) for c in kids.get(k, [])) or any(obtainable(c2) for c in kids.get(k, []) for c2 in [c] if got.get(c)): out[k] = 'b'
        else: out[k] = 'n'
    return out

def tag_lists(D, keys, vers):
    M = D['mons']
    rep = json.load(open(os.path.join(ROOT, 'static/enc/repel.json'))); mods = json.load(open(os.path.join(ROOT, 'static/enc/mods.json')))
    rp = [k for k in keys if not k.startswith('t:') and any(str(M[k]['p']) in rep.get(v, {}) for v in vers)]
    mp = [k for k in keys if not k.startswith('t:') and any(str(M[k]['p']) in mods.get(v, {}) for v in vers)]
    return rp, mp

def family_have(D, keys, v):
    """Which of keys can be had with your own OT in version v (caught, gifted, evolved from or bred from something that is)."""
    mt = method_flags(D, keys, [v])
    return {k for k, s in mt.items() if s != 'n'}

def exclusives(D, keys, vers):
    """key -> versions it is limited to, when it is missing from at least one of vers."""
    have = {v: family_have(D, keys, v) for v in vers}; out = {}
    for k in keys:
        if k.startswith('t:'): continue
        vs = [v for v in vers if k in have[v]]
        if vs and len(vs) < len(vers): out[k] = vs
    return out
