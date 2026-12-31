"""Optical class kerning: measured from the outlines of each master, not typed by hand."""
from engine import *

STEP = 24; Y0 = DESC; N = int((ASC + 40 - DESC)/STEP) + 1
# class name -> (glyph that is measured, members)
LEFT = {'A': 'A', 'C': 'CG', 'D': 'DOQ', 'E': 'E', 'F': 'F', 'H': 'HIJMNU', 'K': 'K', 'L': 'L', 'P': 'P', 'R': 'R', 'S': 'S', 'T': 'T', 'V': 'V', 'W': 'W', 'X': 'X', 'Y': 'Y', 'Z': 'Z', 'B': 'B',
        'a': 'a', 'c': 'c', 'e': 'e', 'f': 'f', 'k': 'k', 'n': 'nhm', 'o': 'obp', 'r': 'r', 's': 's', 't': 't', 'v': 'vy', 'w': 'w', 'x': 'x', 'z': 'z', 'i': 'iludgq',
        'period': ['period', 'comma', 'quotesinglbase', 'quotedblbase', 'ellipsis'], 'hyphen': ['hyphen', 'endash', 'emdash'], 'quoteright': ['quoteright', 'quotedblright', 'quotesingle', 'quotedbl'], 'quoteleft': ['quoteleft', 'quotedblleft'],
        'guilsinglright': ['guilsinglright', 'guillemotright'], 'guilsinglleft': ['guilsinglleft', 'guillemotleft'], 'parenleft': ['parenleft'], 'bracketleft': ['bracketleft', 'braceleft'], 'slash': ['slash'],
        'one': ['one'], 'four': ['four'], 'seven': ['seven']}
RIGHT = {'A': 'A', 'O': 'OCGQ', 'H': 'HBDEFIKLMNPR', 'J': 'J', 'S': 'S', 'T': 'T', 'U': 'U', 'V': 'V', 'W': 'W', 'X': 'X', 'Y': 'Y', 'Z': 'Z',
         'a': 'a', 'o': 'ocedqg', 'f': 'f', 'h': 'hbkl', 'n': 'nmrp', 's': 's', 't': 't', 'u': 'u', 'v': 'vy', 'w': 'w', 'x': 'x', 'z': 'z',
         'period': ['period', 'comma', 'quotesinglbase', 'quotedblbase', 'ellipsis'], 'hyphen': ['hyphen', 'endash', 'emdash'], 'quoteright': ['quoteright', 'quotedblright', 'quotesingle', 'quotedbl'], 'quoteleft': ['quoteleft', 'quotedblleft'],
         'guilsinglleft': ['guilsinglleft', 'guillemotleft'], 'guilsinglright': ['guilsinglright', 'guillemotright'], 'colon': ['colon', 'semicolon'], 'parenright': ['parenright'], 'slash': ['slash'],
         'j': ['j', 'dotlessj'], 'four': ['four'], 'seven': ['seven']}
OPENL = set('AFKLPTVWXYRfkrtvwxzc') | {'seven', 'quoteright', 'quoteleft', 'slash'}
OPENR = set('ATVWXYJvwxztfj') | {'seven', 'quoteright', 'quoteleft', 'slash'}
DIG = {'one', 'four', 'seven'}
PUNCT = {'colon', 'bracketleft', 'period', 'hyphen', 'quoteright', 'quoteleft', 'guilsinglright', 'guilsinglleft', 'parenleft', 'parenright', 'slash'}
CLOSED = set('HDOBSnoaeisuhCEGU')


def profile(g, dx, adv):
    lo, hi = [None]*N, [None]*N
    for c in g.cons:
        if c.hole: continue
        for t, q, _ in c.closed():
            pts = [q[0], q[1]] if t == 'L' else [bez(q, i/10) for i in range(11)]
            for a, b in zip(pts, pts[1:]):
                k = max(1, int(abs(b[1] - a[1])/8))
                for i in range(k + 1):
                    x, y = a[0] + (b[0]-a[0])*i/k, a[1] + (b[1]-a[1])*i/k; j = int((y - Y0)/STEP)
                    if 0 <= j < N: lo[j] = x if lo[j] is None else min(lo[j], x); hi[j] = x if hi[j] is None else max(hi[j], x)
    def spread(v, f):
        out = []
        for i in range(N):
            z = [v[j] for j in range(max(0, i-1), min(N, i+2)) if v[j] is not None]; out.append(f(z) if z else None)
        return out
    lo, hi = spread(lo, min), spread(hi, max)
    return [None if v is None else v for v in lo], [None if v is None else adv - v for v in hi]


def kern_feature(p, box, comp, ss1):
    # the drawing was already shifted by its side bearing
    pr = {}
    def prof(n):
        if n not in pr: g, dx, adv = box[n]; pr[n] = profile(g, dx, adv)
        return pr[n]
    cap = p.lerp(3.4, 3.35, 4.3)*p.SB; asc = set('ABCDEFGHIJKLMNOPQRSTUVWXYZhbkldf') | {'quoteright', 'quoteleft', 'slash', 'parenleft', 'parenright', 'bracketleft'} | DIG
    def gap(l, r):
        rr, ll = prof(l)[1], prof(r)[0]; top = CH if l in asc or r in asc else p.xh
        d = []; mn = 9e9
        for i in range(N):
            y = Y0 + (i + .5)*STEP; a, b = rr[i], ll[i]
            if a is not None and b is not None: mn = min(mn, a + b)
            if 0 <= y <= top: d.append(cap if a is None or b is None else min(cap, a + b))
        return sum(d)/len(d), mn
    refc = (gap('H', 'H')[0] + gap('O', 'O')[0])/2; refl = (gap('n', 'n')[0] + gap('o', 'o')[0])/2; refm = (gap('H', 'n')[0] + gap('H', 'o')[0])/2
    val = {}
    for l, lm in LEFT.items():
        for r, rm in RIGHT.items():
            if l not in OPENL and r not in OPENR: continue
            if (l in PUNCT and r in CLOSED and l != 'quoteright' and l != 'quoteleft') or (r in PUNCT and l in CLOSED and r not in ('quoteright', 'quoteleft')): continue
            if l in PUNCT and r in PUNCT or l == r == 'seven': continue
            if r == 'j' and l not in ('parenleft', 'bracketleft', 'f', 'slash'): continue
            if (l in DIG or r in DIG) and not (l in DIG | PUNCT and r in DIG | PUNCT): continue
            s, mn = gap(l, r); ref = refc if ((l.isupper() and r.isupper()) or l in DIG or r in DIG) else refl if not (l in asc or r in asc) else refm
            k = -(s - ref)*.92; pct = l in PUNCT or r in PUNCT
            if pct: k *= .85
            if l == 'r' and r == 'hyphen': k *= .4
            room = p.SB*(.95 if not pct or r == 'colon' else .75)
            k = max(k, -(max(0, mn - room))) if mn < 9e8 else k
            k = min(k, p.SB*.30 if mn < p.SB*.9 else 0)
            if mn < p.SB*.72: k = max(k, p.SB*.72 - mn)   # open pairs that would touch
            if abs(k) < 5: k = 0
            val[l, r] = round(k*S_)
    inv = {}
    for n, (b, m, c) in comp.items():
        if m == 'caronalt' or b in ('dotlessi', 'dotlessj'): continue
        inv.setdefault(b, []).append(n)
        if n in ss1: inv.setdefault('a.ss01', []).append(n + '.ss01')
    extra_l = {'A': [], 'E': ['AE', 'OE'], 'D': ['Oslash', 'Eth', 'Dcroat'], 'o': ['oslash', 'thorn', 'germandbls'], 'e': ['ae', 'oe'], 'H': [], 'i': ['a.ss01', 'dotlessi'], 'n': ['hbar'], 'L': ['Lslash']}
    extra_r = {'A': ['AE'], 'O': ['Oslash', 'OE'], 'H': ['Thorn'], 'o': ['oslash', 'oe', 'a.ss01'], 'a': ['ae'], 'h': ['thorn', 'germandbls']}
    def members(k, lst, ex):
        out = []
        for b in list(lst) + ex.get(k, []): out += [b] + inv.get(b, [])
        return '[' + ' '.join(out) + ']'
    f = ['feature kern { lookup KERN {']
    for k, m in LEFT.items(): f.insert(0, f'@L_{k} = {members(k, m, extra_l)};')
    for k, m in RIGHT.items(): f.insert(0, f'@R_{k} = {members(k, m, extra_r)};')
    for (l, r), v in val.items(): f.append(f'pos @L_{l} @R_{r} {v};')
    for l in 'TVWYFPf': f.append(f"pos @L_{l} [uni00EF uni00EE uni0129 uni012B] {round(p.lerp(0, 20, 40)*p.wd(.75, 1, 1)*S_)};")
    f.append(f"pos [uni010F uni0165 uni013E] [a o e c d q g s n m r p u v w z] {round(-p.SB*S_)};")
    fam = lambda b: ' '.join([b] + inv.get(b, []))           # tails that would run into the hook of j
    jj = 'dotlessj ' + fam('j')
    for l, m, o in (('g', fam('g'), 0), ('g', 'uni0105 uni0173', p.lerp(.40, .25, .50)), ('g', 'uni012F', p.lerp(.36, .10, 0)), ('j', jj, 0), ('eng', 'eng', 0)):
        k = max(0, p.SB*.42 - gap(l, 'j')[1]) + p.SB*o                # o: the ogonek reaches further right
        f.append(f'enum pos [{m}] [{jj}] {round(k*S_)};')
    f.append(f"enum pos [q Q comma semicolon quotesinglbase quotedblbase bracketright] @R_j {round(p.lerp(0, 14, 60)*S_)};")
    if not p.rounded: f.append(f"enum pos Q [@R_A @R_X] {round(p.lerp(-12, -22, -20)*S_)};")
    for n, k in (('one', p.lerp(16, 30, 38) + (p.lerp(6, 14, 32) if p.rounded else 0)), ('seven', p.lerp(34, 44, 52)), ('nine', p.lerp(0, 0, 12))): f.append(f'pos fraction {n}.dnom {round(k*p.wd(.75, 1, 1.12)*S_)};')   # flags that would run into the slash
    f.append('} KERN; } kern;'); return '\n'.join(f)


S_ = 2
