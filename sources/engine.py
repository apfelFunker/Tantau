"""Tantau drawing engine: every glyph is a function of (weight, width, optical size, style).

Outlines are drawn as cubics in a 1000-unit space. Point structure never depends on
the parameters, so any two masters interpolate.
"""
import math

CH, ASC, DESC = 712, 742, -198


class Con:
    """One contour. The r flag marks a free corner that Tantau Rounded softens."""

    dot = oval_hole = False

    def __init__(s, x, y, r=1, hole=False):
        s.start = (x, y, r); s.seg = []; s.hole = hole; s.cur = (x, y)

    def L(s, x, y, r=1):
        s.seg.append(('L', (x, y), r)); s.cur = (x, y); return s

    def C(s, a, b, c, d, x, y, r=0):
        s.seg.append(('C', (a, b), (c, d), (x, y), r)); s.cur = (x, y); return s

    def hq(s, x, y, kh=.57, kv=.57, lean=0, r=0):
        """leave horizontally, arrive vertically (lean tilts the arrival)"""
        a, b = s.cur
        return s.C(a + (x - a) * kh, b, x + lean, y - (y - b) * kv, x, y, r)

    def vq(s, x, y, kh=.57, kv=.57, lean=0, r=0):
        """leave vertically, arrive horizontally"""
        a, b = s.cur
        return s.C(a + lean, b + (y - b) * kv, x - (x - a) * kh, y, x, y, r)

    def map(s, f):
        n = Con(*f(*s.start[:2]), s.start[2], s.hole)
        for g in s.seg:
            n.seg.append((g[0],) + tuple(f(*p) for p in g[1:-1]) + (g[-1],))
        return n

    def closed(s):
        """segments as (type, points incl. start, corner flag at end), explicit closing line"""
        out = []; cur = s.start[:2]
        for g in s.seg:
            out.append((g[0], (cur,) + g[1:-1], g[-1])); cur = g[-2]
        if s.needs_close:
            out.append(('L', (cur, s.start[:2]), s.start[2]))
        else:
            t, p, _ = out[-1]
            out[-1] = (t, p[:-1] + (s.start[:2],), s.start[2])
        return out

    # a contour whose last segment is drawn back onto the start sets this to False
    needs_close = True

    def end(s):
        s.needs_close = False; return s


def split(p, t):
    a, b, c, d = p
    m = lambda u, v: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
    ab, bc, cd = m(a, b), m(b, c), m(c, d); x, y = m(ab, bc), m(bc, cd); z = m(x, y)
    return (a, ab, x, z), (z, y, cd, d)


def bez(p, t):
    u = 1 - t
    return tuple(u**3 * p[0][i] + 3*u*u*t * p[1][i] + 3*u*t*t * p[2][i] + t**3 * p[3][i] for i in (0, 1))


def seglen(p):
    if len(p) == 2: return math.dist(*p)
    q = [bez(p, i / 16) for i in range(17)]
    return sum(math.dist(q[i], q[i + 1]) for i in range(16))


def t_at(p, d):
    q = p[0]; acc = 0
    for i in range(1, 129):
        n = bez(p, i / 128); e = math.dist(q, n)
        if acc + e >= d: return (i - 1 + (d - acc) / max(e, 1e-9)) / 128
        acc += e; q = n
    return 1


def trim(seg, d, at_end):
    t, p, r = seg; n = seglen(p)
    if n < 1e-6 or d <= 0: return seg
    d = min(d, n * .96)
    if t == 'L':
        f = d / n; a, b = p
        if at_end: b = (b[0] + (a[0] - b[0]) * f, b[1] + (a[1] - b[1]) * f)
        else: a = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        return (t, (a, b), r)
    if at_end: return (t, split(p, t_at(p, n - d))[0], r)
    return (t, split(p, t_at(p, d))[1], r)


def tan_end(p):
    for q in reversed(p[:-1]):
        if math.dist(q, p[-1]) > 1e-6: return unit(p[-1][0] - q[0], p[-1][1] - q[1])
    return (1, 0)


def tan_start(p):
    for q in p[1:]:
        if math.dist(q, p[0]) > 1e-6: return unit(q[0] - p[0][0], q[1] - p[0][1])
    return (1, 0)


def unit(x, y):
    n = math.hypot(x, y) or 1; return (x / n, y / n)


def round_corners(segs, rad):
    """replace each flagged corner by a curve; also flagged corners always emit one"""
    if not rad: return [(t, p) for t, p, _ in segs]
    n = len(segs); lens = [seglen(s[1]) for s in segs]; ds = []
    for i in range(n):
        j = (i + 1) % n; fl = segs[i][2]
        u, v = tan_end(segs[i][1]), tan_start(segs[j][1])
        phi = math.acos(max(-1, min(1, u[0]*v[0] + u[1]*v[1])))
        ds.append(rad * fl * max(.35, min(2.6, math.tan(min(phi, 2.9)/2))) if fl else 0)
    # neighbouring corners share an edge in proportion to what each needs
    raw = list(ds)
    for i in range(n):
        for k in (i, (i + 1) % n):
            tot = raw[k-1] + raw[k]
            if raw[i] and tot: ds[i] = min(ds[i], raw[i] * lens[k] * (.98 if segs[k][0] == 'L' else .60) / tot)
    cut = list(segs); caps = {}
    for i in range(n):                                  # free end of a curved stroke: one square cut, one half circle
        j, k = (i + 1) % n, (i + 2) % n
        if segs[i][2] == 2 and segs[j][0] == 'L' and segs[i][0] == segs[k][0] == 'C':
            A, B = segs[i][1], segs[k][1]; A_ = A if seglen(A) >= seglen(B) else tuple(reversed(B)); I_ = tuple(reversed(B)) if A_ is A else A
            P, Q = A_[3], I_[3]; lo, hi = .35, 1; up = 1 if A_[0][1] > P[1] else -1
            for _ in range(24):                                 # A_ = outer edge, I_ = inner edge; furthest cut whose cap stays behind the flat cut
                t = (lo + hi)/2; q = split(A_, t)[0]; d = tan_end(q); nx = (-d[1], d[0]); w = (Q[0] - P[0])*nx[0] + (Q[1] - P[1])*nx[1]
                if w < 0: nx = (-nx[0], -nx[1]); w = -w
                w = max(w, math.dist(P, Q)*.62)
                if (q[3][1] + nx[1]*w/2 - P[1])*up > w/2: lo = t
                else: hi = t
            o = split(A_, t)[0]; a = o[3]; e = (a[0] + nx[0]*w, a[1] + nx[1]*w); z = math.dist(e, I_[0])
            f0 = z/math.dist(o[0], o[3])                        # inner edge runs parallel to the outer one
            inn = (I_[0], (I_[0][0] + (o[1][0] - o[0][0])*f0, I_[0][1] + (o[1][1] - o[0][1])*f0), (e[0] - (o[3][0] - o[2][0])*f0, e[1] - (o[3][1] - o[2][1])*f0), e)
            q2 = inn[2]; s2 = 1 if I_[0][1] < e[1] else -1; inn = (inn[0], inn[1], (q2[0], I_[0][1] + max(0, (q2[1] - I_[0][1])*s2)*s2), e)      # never dips past its own apex
            r = w/2; m = ((a[0] + e[0])/2 + d[0]*r, (a[1] + e[1])/2 + d[1]*r); h = r*.5523
            c1 = (a, (a[0] + d[0]*h, a[1] + d[1]*h), (m[0] - nx[0]*h, m[1] - nx[1]*h), m); c2 = (m, (m[0] + nx[0]*h, m[1] + nx[1]*h), (e[0] + d[0]*h, e[1] + d[1]*h), e)
            if A_ is A: cut[i] = ('C', o, 1); cut[k] = ('C', tuple(reversed(inn)), segs[k][2]); caps[i] = [('C', c1), ('C', c2)]
            else: cut[i] = ('C', inn, 1); cut[k] = ('C', tuple(reversed(o)), segs[k][2]); caps[i] = [('C', tuple(reversed(c2))), ('C', tuple(reversed(c1)))]
    ends = {(i + 1) % n for i in caps}
    for i in range(n):
        if segs[i][2] and i not in caps and i not in ends:
            j = (i + 1) % n
            cut[i] = trim(cut[i], ds[i], True); cut[j] = trim(cut[j], ds[i], False)
    out = []
    for i in range(n):
        if i in ends: continue
        out.append((cut[i][0], cut[i][1]))
        if i in caps: out += caps[i]
        elif segs[i][2]:
            j = (i + 1) % n; a = cut[i][1][-1]; b = cut[j][1][0]
            u, v = tan_end(cut[i][1]), tan_start(cut[j][1])
            phi = math.acos(max(-1, min(1, u[0]*v[0] + u[1]*v[1])))
            k = 4/3 * math.tan(phi/4) / math.tan(phi/2) if .05 < phi < 3.1 else .6
            h = ds[i] * k
            out.append(('C', (a, (a[0]+u[0]*h, a[1]+u[1]*h), (b[0]-v[0]*h, b[1]-v[1]*h), b)))
    return out


def flat_area(segs):
    pts = []
    for s in segs:
        p = s[1]
        pts += [p[0]] if len(p) == 2 else [bez(p, i / 8) for i in range(8)]
    return sum(pts[i-1][0]*pts[i][1] - pts[i][0]*pts[i-1][1] for i in range(len(pts))) / 2


def reverse(segs):
    return [(t, tuple(reversed(p))) for t, p in reversed(segs)]


# ---------------------------------------------------------------- parameters
WG, WD, OP = (100, 400, 900), (62.5, 100, 125), (17, 28)


def pick(tab, wg, wd):
    return tab[WG.index(wg)][WD.index(wd)]


class P:
    """measurements for one master"""

    def __init__(p, wght=400, wdth=100, opsz=28, mono=False, rounded=False):
        p.wght, p.wdth, p.opsz, p.mono, p.rounded = wght, wdth, opsz, mono, rounded
        text = opsz == 17
        g = lambda t: pick(t, wght, wdth)
        V = g([[21, 23, 24], [73, 83, 87], [122, 176, 196]])
        H = g([[20, 21, 22], [66, 73, 75], [98, 127, 132]])
        p.cw = g([[.70, 1.23, 1.58], [.53, 1, 1.32], [.40, .74, 1.02]])
        p.SB = g([[50, 80, 98], [44, 71, 87], [30, 44, 56]])
        if text:
            f = {100: 1.30, 400: 1.055, 900: .97}[wght]
            V *= f; H *= f * (1.02 if wght == 400 else 1)
            p.cw *= {100: 1.0, 400: 1.02, 900: 1.03}[wght]
            p.SB += {62.5: 6, 100: 9, 125: 11}[wdth]
        if mono: V = {100: 26, 400: 82, 900: 150}[wght]; H = {100: 24, 400: 74, 900: 118}[wght]
        if rounded: p.SB += 2; V *= 1.02; H *= 1.03
        p.V, p.H = V, H
        p.VC, p.HC = V * 1.075, H * 1.05
        p.xh = 532 if text else 522
        if mono: p.xh = 530
        p.ov = {100: 9, 400: 11, 900: 13}[wght]
        # curve tension: narrow designs flatten their sides, wide ones their tops
        p.kh, p.kv = {62.5: (.60, .72), 100: (.575, .60), 125: (.64, .60)}[wdth]
        p.text = text; p.sk = 0                 # slant, set for the italic
        p.rad = V * .54 if rounded else 0
        p.t = (wght - 400) / 500 if wght >= 400 else (wght - 400) / 300  # -1 .. 1

    def lerp(p, a, b, c):
        """value at thin, regular, black"""
        return {100: a, 400: b, 900: c}[p.wght]

    def wd(p, a, b, c):
        return {62.5: a, 100: b, 125: c}[p.wdth]

    def w(p, w0, n=2, cap=False):
        """outline width from its regular width: counters scale, stems are added back"""
        v0, v = (89, p.VC) if cap else (83, p.V)
        if p.mono:
            t = 466 + (w0 - 500) * (.20 if w0 > 500 else .34)
            return max(330, min(t, 536)) + p.lerp(-8, 0, 34) * (1 if t < 520 else .4)
        return (w0 - n * v0) * p.cw + n * v

    def dense(p, W, n=3, cap=False, share=.60):
        """stem for crowded letters: never lets stems eat more than `share` of the width"""
        return min((p.VC if cap else p.V) * p.lerp(1, .97, .94), W * share / n)

    def small(p, s):
        """parameters for a glyph that will be scaled by s but keep its colour"""
        q = P.__new__(P); q.__dict__.update(p.__dict__)
        f = p.lerp(1.0, .76, .64) / s
        q.V, q.H, q.VC, q.HC = p.V*f, p.H*f, p.VC*f, p.HC*f
        q.cw = p.cw * p.lerp(1, .90, .88); q.rad = p.rad * f
        return q


# ---------------------------------------------------------------- glyph container
class G:
    def __init__(g, p, W=0, l=1, r=1):
        g.p, g.W, g.l, g.r = p, W, l, r; g.cons = []; g.top = None; g.bot = None; g.adv = None

    def M(g, x, y, r=1, hole=False):
        c = Con(x, y, r, hole); g.cons.append(c); return c

    def rect(g, x0, y0, x1, y1, r='1111'):
        """corner flags: bottom-left, bottom-right, top-right, top-left"""
        f = [int(k) for k in r]
        return g.M(x0, y0, f[0]).L(x1, y0, f[1]).L(x1, y1, f[2]).L(x0, y1, f[3])

    def poly(g, pts, r=None):
        r = r or '1' * len(pts); c = g.M(*pts[0], int(r[0]))
        for q, f in zip(pts[1:], r[1:]): c.L(*q, int(f))
        return c

    def oval(g, x0, y0, x1, y1, hole=False, kh=None, kv=None):
        p = g.p; kh = kh or p.kh; kv = kv or p.kv; cx, cy = (x0+x1)/2, (y0+y1)/2
        c = g.M(x1, cy, 0, hole); c.oval_hole = hole
        c.vq(cx, y1, kh, kv).hq(x0, cy, kh, kv).vq(cx, y0, kh, kv).hq(x1, cy, kh, kv)
        return c.end()

    def ring(g, x0, y0, x1, y1, V, H, **k):
        g.oval(x0, y0, x1, y1, **k); g.oval(x0+V, y0+H, x1-V, y1-H, True, **k)

    def dot(g, cx, cy, d):
        g.oval(cx-d/2, cy-d/2, cx+d/2, cy+d/2, kh=.5523, kv=.5523); g.cons[-1].dot = True

    def shift(g, dx, dy=0):
        g.cons = [c_map(c, lambda x, y: (x+dx, y+dy)) for c in g.cons]; return g

    def scale(g, sx, sy=None, dx=0, dy=0):
        sy = sx if sy is None else sy
        g.cons = [c_map(c, lambda x, y: (x*sx+dx, y*sy+dy)) for c in g.cons]; g.W *= abs(sx); return g

    def flipx(g):
        W = g.W; g.cons = [c_map(c, lambda x, y: (W-x, y)) for c in g.cons]
        g.l, g.r = g.r, g.l; return g

    def turn(g, h):
        W = g.W; g.cons = [c_map(c, lambda x, y: (W-x, h-y)) for c in g.cons]
        g.l, g.r = g.r, g.l; return g

    def flipy(g, h):
        g.cons = [c_map(c, lambda x, y: (x, h-y)) for c in g.cons]; return g

    def add(g, o, dx=0, dy=0):
        g.cons += [c_map(c, lambda x, y: (x+dx, y+dy)) for c in o.cons]; return g

    # -- strokes along a skeleton, thinner where they run horizontally
    def stroke(g, start, segs, V=None, H=None, r=(1, 1), jr=None):
        """segs: ('L',(x,y)) or ('C',a,b,c). r flags round either end."""
        V = V or g.p.V; H = H or g.p.H; path = []; cur = start
        for s in segs: path.append((cur,) + tuple(s[1:])); cur = s[-1]

        def th(d): return math.sqrt((V*d[1])**2 + (H*d[0])**2)
        def side(sg):
            res = []
            for i, q in enumerate(path):
                a, b = tan_start(q), tan_end(q)
                pa = tan_end(path[i-1]) if i else a
                nb = tan_start(path[i+1]) if i < len(path)-1 else b
                def off(pt, u, v):
                    m = unit(u[0]+v[0], u[1]+v[1]); c = max(.3, m[0]*u[0]+m[1]*u[1]); h = th(m)/2/c*sg
                    return (pt[0]-m[1]*h, pt[1]+m[0]*h)
                A, B = off(q[0], pa, a), off(q[-1], b, nb)
                if len(q) == 2: res.append(('L', (A, B))); continue
                f = math.dist(A, B) / max(1e-6, math.dist(q[0], q[-1]))
                l1, l2 = math.dist(q[0], q[1])*f, math.dist(q[2], q[3])*f
                res.append(('C', (A, (A[0]+a[0]*l1, A[1]+a[1]*l1), (B[0]-b[0]*l2, B[1]-b[1]*l2), B)))
            return res
        L, R = side(1), reverse(side(-1))
        c = g.M(*L[0][1][0], r[0])
        def emit(lst, last, js):
            for i, (t, q) in enumerate(lst):
                f = last if i == len(lst)-1 else js[i]
                c.L(*q[1], f) if t == 'L' else c.C(*q[1], *q[2], *q[3], f)
        jr = jr or (0,)*len(path); emit(L, r[1], (0,)*len(path)); c.L(*R[0][1][0], r[1]); emit(R, r[0], tuple(reversed(jr)))
        return c


def c_map(c, f):
    n = c.map(f); n.needs_close = c.needs_close; n.dot = c.dot; n.oval_hole = c.oval_hole; return n


def hwid(t, dx, dy):
    """horizontal width of a diagonal of thickness t"""
    return t * math.hypot(dx, dy) / abs(dy)


def hws(p, t, dx, dy):
    """like hwid, dx signed (run to the right going up), corrected for the slant"""
    return t*math.hypot(dx + p.sk*dy, dy)/abs(dy)


def finish(cons, p, skew=0):
    """round, orient and optionally slant -> list of cubic/line segment lists"""
    out = []
    for c in cons:
        s = round_corners(c.closed(), p.rad)
        a = flat_area(s)
        want_cw = not c.hole  # TrueType: filled contours run clockwise (negative area)
        if (a > 0) == want_cw: s = reverse(s)
        if skew:
            ys = [y for _, q in s for _, y in q]; cy = (min(ys) + max(ys))/2; e = p.lerp(.015, .035, .045) if c.oval_hole else 0
            s = [(t, tuple((x + (cy if c.dot else y)*skew + (y - cy)*e, y) for x, y in q)) for t, q in s]
        out.append(s)
    return out
