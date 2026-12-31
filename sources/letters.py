"""Tantau letters and figures."""
import math
from engine import *

GL = {}
TE = lambda p: p.wd(.30, .345, .345); TG = lambda p: p.wd(1.05, 1.14, 1.14)


def glyph(*names):
    def d(f):
        for n in names: GL[n] = f
        return f
    return d


# ---------------------------------------------------------------- shared parts
def arch(g, x0, W, V, foot=0, H=None, xh=None, hidden=.4, dep=None):
    """shoulder that springs from a stem at x0..x0+V and lands as a stem ending at x0+W"""
    p = g.p; H = H or p.H; xh = xh or p.xh; T = xh + p.ov
    a = dep or p.lerp(p.wd(56, 86, 86), 78, 84)
    cxo = x0 + V + (W - V) * p.lerp(.50, .53, .55); cxi = x0 + V + (W - 2*V) * .52
    R = x0 + W; ys = T - (T) * p.wd(.30, .40, .37); yi = T - H - (T - H) * p.wd(.27, .32, .30)
    X, Y = cxo - x0 - V, T - xh + a; ys_ = max(xh - a - V*(1 - hidden)*(Y*.62)/(X*.26), yi + 12)
    c = g.M(x0 + V*hidden, ys_, 0).L(x0 + V, xh - a, 0)
    c.C(x0 + V + X*.26, xh - a + Y*.62, cxo - X*.42, T, cxo, T)
    c.hq(R, ys, p.kh, p.kv).L(R, foot).L(R - V, foot).L(R - V, ys - p.lerp(0, 0, p.wd(46, 30, 20)), 0)
    c.vq(cxi, T - H, p.kh, p.kv)
    c.hq(x0 + V, yi - p.lerp(16, 12, 8), p.kh, p.kv).L(x0 + V*hidden, yi - p.lerp(16, 12, 8), 0)
    return c


def bowl(g, W, V, top, bot, H=None, a=None, Vr=None):
    """round bowl on a stem that stands at 0..V; open where the stem closes it"""
    p = g.p; H = H or p.H; a = a or p.lerp(p.wd(58, 82, 84), 78, 84); Vr = Vr or V * p.lerp(1, 1.03, 1.03)
    T, B = top + p.ov, bot - p.ov; m = (T + B)/2; cx = V + (W - V)*p.lerp(.49, .50, .50)
    ci = V + (W - Vr - V)*.51; X = cx - V; Y = p.ov + a; h = V*.4
    drop = (T - H - m) * p.lerp(.365, .34, .30)
    c = g.M(h, top - a, 0).L(V, top - a, 0)
    c.C(V + X*.26, top - a + Y*.62, cx - X*.42, T, cx, T).hq(W, m, p.kh, p.kv)
    c.vq(cx, B, p.kh, p.kv).C(cx - X*.42, B, V + X*.26, bot + a - Y*.62, V, bot + a)
    c.L(h, bot + a, 0).L(h, m - drop, 0).L(V, m - drop, 0)
    c.vq(ci, B + H, p.kh, p.kv).hq(W - Vr, m, p.kh, p.kv).vq(ci, T - H, p.kh, p.kv)
    c.hq(V, m + drop, p.kh, p.kv).L(h, m + drop, 0)
    return c


def stem(g, x, V, y0, y1, r='1111'): return g.rect(x, y0, x + V, y1, r)


def diag(g, xb, yb, xt, yt, wb, wt=None, r='1111'):
    """diagonal with horizontal cuts; xb/xt are the left ends of its foot and head"""
    wt = wt or wb
    return g.poly([(xb, yb), (xb + wb, yb), (xt + wt, yt), (xt, yt)], r)


def cut(x0, T, x1, ym, yt, kh, kv):
    """quarter curve from the apex (x0,T) to (x1,ym), kept only as far as height yt"""
    q = ((x0, T), (x0 + (x1-x0)*kh, T), (x1, ym + (T-ym)*(1-kv)), (x1, ym)); lo, hi = 0, 1
    for _ in range(40):
        t = (lo + hi)/2
        if (bez(q, t)[1] - yt)*(T - ym) > 0: lo = t
        else: hi = t
    return split(q, t)[0], (bez(q, t)[0] - x0)/(x1 - x0)


def arc(cx, ci, T, H, V, x, yt, ym, kh, kv):
    """outer and inner arc of an open terminal that ends at (x, yt)"""
    k = cut(cx, T, x, ym, yt, kh, kv)[1]; X = cx + (x - cx)/k; s_ = 1 if T > ym else -1; d_ = 1 if x > cx else -1
    return cut(cx, T, X, ym, yt, kh, kv)[0], cut(ci, T - H*s_, X - V*d_, ym, yt, kh, kv)[0]


def fw(c, a, r=0): return c.C(*a[1], *a[2], *a[3], r)
def bk(c, a, r=0): return c.C(*a[2], *a[1], *a[0], r)


def open_round(g, W, x, V, H, T, B, cx, ci, yt, yb, x0=0, ext=0):
    """C shape shared by c, C and Euro"""
    p = g.p; m = (T + B)/2
    a, b = arc(cx, ci, T, H, V, x, yt, m - ext, p.kh, p.kv); d, e = arc(cx, ci, B, H, V, x, yb, m + ext, p.kh, p.kv)
    c = g.M(*a[3]); bk(c, a); c.hq(x0, m, p.kh, p.kv).vq(cx, B, p.kh, p.kv); fw(c, d, 2); c.L(*e[3]); bk(c, e)
    c.hq(x0 + V, m, p.kh, p.kv).vq(ci, T - H, p.kh, p.kv); fw(c, b, 2); return c


# ---------------------------------------------------------------- lowercase
@glyph('n')
def n(p):
    W = p.w(440); g = G(p, W); stem(g, 0, p.V, 0, p.xh); arch(g, 0, W, p.V); g.r = .93; return g


@glyph('h')
def h(p):
    W = p.w(440); g = G(p, W); stem(g, 0, p.V, 0, ASC); arch(g, 0, W, p.V); g.r = .93; return g


@glyph('m')
def m(p):
    W = p.w(718, 3)
    if p.mono: W = 524
    V = p.dense(W, 3, share=.58 if not p.mono else .60)
    g = G(p, W, .97 if not p.mono else 1, .93); half = (W + V)/2
    stem(g, 0, V, 0, p.xh); arch(g, 0, half, V); arch(g, half - V, half, V, hidden=p.lerp(.1, .5, .6)); return g


@glyph('u')
def u(p): g = n(p).turn(p.xh); return g


@glyph('l')
def l(p):
    if p.mono: return mono_l(p)
    g = G(p, p.V); stem(g, 0, p.V, 0, ASC); return g


def mono_l(p, top=ASC, x=.0):
    W = 440 + p.lerp(-4, 0, 26); V, H = p.V, p.H; s = W*.36; r = V*.5 + 118
    g = G(p, W); c = g.M(0, top).L(s + V, top).L(s + V, r, 0)
    c.vq(s + V + (r - H)*.95, H, .57, .57).L(W, H).L(W, 0).L(s + V + (r - H)*.80, 0, 0)
    c.hq(s, r + 18, .60, .60).L(s, top - H, 0).L(0, top - H); return g


def doty(p): return p.xh + p.lerp(150, 143, 143)


def dotsize(p): return p.V * p.lerp(1.55, 1.24, 1.04)


@glyph('dotlessi')
def dotlessi(p):
    if p.mono:
        W = 440 + p.lerp(-4, 0, 26); g = G(p, W); V, H = p.V, p.H; x = W*.5 - V*.5 + 8
        stem(g, x, V, 0, p.xh, '0011'); g.rect(20, p.xh - H, x + V*.5, p.xh, '1001'); g.rect(0, 0, W, H); return g
    g = G(p, p.V); stem(g, 0, p.V, 0, p.xh); return g


@glyph('i')
def i(p):
    g = dotlessi(p); d = dotsize(p); cx = p.V/2 + ((g.W*.5 - p.V*.5 + 8) if p.mono else 0)
    g.dot(cx, doty(p), d); return g


@glyph('dotlessj')
def dotlessj(p):
    V, H = p.V, p.H; reach = p.w(170, 1) + p.lerp(0, 10, 54) if not p.mono else 330; x = reach - V
    if p.mono: x = 250 + p.lerp(0, 0, 14); reach = x + V
    g = G(p, reach); D = DESC; r = max(min(150, reach*.85), V + 42)
    c = g.M(reach, p.xh).L(reach, D + r, 0)
    xl = min(0, reach - r*1.02 - p.lerp(0, 0, p.wd(0, 22, 22)) - H*.56) if p.rounded else 0; c.vq(reach - r*1.02, D, .60, .60).L(xl, D).L(xl, D + H).L(reach - r*1.02 - p.lerp(-2, -2, p.wd(-2, 22, 22)), D + H, 0)
    c.hq(x, D + max(r + 6 - p.lerp(0, 0, p.wd(0, 24, 24)), H + 44), .60, .60).L(x, p.xh)
    if p.mono: g.rect(20, p.xh - H, x + V*.5, p.xh, '1001')
    else: g.off = reach - V
    return g


@glyph('j')
def j(p):
    g = dotlessj(p); d = dotsize(p)
    g.dot(g.W - p.V/2, doty(p), d); return g


@glyph('b')
def b(p): W = p.w(490); g = G(p, W, 1, .58); stem(g, 0, p.V, 0, ASC); bowl(g, W, p.V, p.xh, 0); return g


@glyph('p')
def p_(p): W = p.w(490); g = G(p, W, 1, .58); stem(g, 0, p.V, DESC, p.xh); bowl(g, W, p.V, p.xh, 0); return g


@glyph('d')
def d(p): return b(p).flipx()


@glyph('q')
def q(p): return p_(p).flipx()


@glyph('g')
def g_(p):
    W = p.w(490); V, H = p.V, p.H; g = G(p, W, 1, .58); bowl(g, W, V, p.xh, p.lerp(0, 4, 14)); g.flipx()
    B = DESC - p.ov + 2; cx = W*.49; Ht = H*p.lerp(1, .97, .84); yt = B + p.lerp(104, 124, 158); x0 = W*p.lerp(.055, .06, .055)
    c = g.M(W, p.xh).L(W, B + 196, 0).vq(cx, B, p.kh, p.kv); o_, i_ = arc(cx, cx, B, Ht, V*p.lerp(.98, .96, .84), x0, yt, B + (yt - B)*TG(p), p.kh, p.kv)
    fw(c, o_, 2); c.L(*i_[3]); bk(c, i_); c.hq(W - V, B + 200, p.kh, p.kv).L(W - V, p.xh)
    return g


@glyph('o')
def o(p):
    W = p.w(528); g = G(p, W, .58, .58)
    g.ring(0, -p.ov, W, p.xh + p.ov, p.V*1.03, p.H); return g


def cterm(p): return p.lerp(.285, .290, .318) + (-.02 if p.text else 0)


@glyph('c')
def c(p):
    W = p.w(490)*.975; V, H = p.V*1.03, p.H; T, B = p.xh + p.ov, -p.ov; g = G(p, W, .58, .38); f = cterm(p) + p.lerp(0, 0, .012)
    cx = W*.525; open_round(g, W, W, V, H, T, B, cx, cx + W*p.lerp(0, .004, .01), T - p.xh*f, B + p.xh*f); return g


@glyph('e')
def e(p):
    W = p.w(512); V, H = p.V*1.03, p.H; T, B = p.xh + p.ov, -p.ov; g = G(p, W, .58, .52)
    Hb = p.H*p.lerp(1, .95, .84); yb = p.xh*p.lerp(.475, .455, .41); cx = W*.505; ci = W*.5
    m = p.xh*.515; R = W*.972; yt = B + p.xh*(cterm(p) - p.lerp(.025, .020, .012)); t = V*p.lerp(.97, .95, .80); bot = B + H
    c = g.M(W, yb, 1).L(W, m, 0).vq(cx, T, p.kh, p.kv).hq(0, p.xh/2, p.kh, p.kv).vq(cx, B, p.kh, p.kv)
    o_, i_ = arc(cx, ci + W*.01, B, H, t, R, yt, p.xh*TE(p), p.kh, p.kv); fw(c, o_, 2); c.L(*i_[3]); bk(c, i_)
    c.hq(V, yb, p.kh, p.kv).L(V, yb, 0)
    yc = yb + Hb; top = T - H
    k = g.M(V, yc, 0, hole=True); k.vq(ci, top, p.kh, p.kv + .04).hq(W - V, yc, p.kh, p.kv + .04)
    return g


@glyph('a')
def a(p):
    W = p.w(452); V, H = p.V, p.H*p.lerp(1, .98, .92); T, B = p.xh + p.ov, -p.ov; g = G(p, W, .54, .90)
    x0 = W*.045; yt = T - p.xh*p.lerp(.272, .282, .31); cx = W*.50; ys = T - p.xh*p.wd(.29, .355, .33)
    c = g.M(W, 0).L(W, ys, 0).vq(cx, T, p.kh, p.kv); o_, i_ = arc(cx, W*.485, T, H, V*p.lerp(.98, .96, .86), x0, yt, p.xh*(1 - TE(p)), p.kh, p.kv)
    fw(c, o_, 2); c.L(*i_[3]); bk(c, i_); c.hq(W - V, ys - H*.35, p.kh, p.kv).L(W - V, 0)
    Hm = H*p.lerp(1, .93, .84); y2 = p.xh*p.lerp(.595, .605, .625); ym = (y2 + B)/2 - 4; xs = W*.47
    j = p.lerp(92, 100, 96); cb = W*.40; h = W - V*.4
    c = g.M(h, y2, 0).L(xs, y2, 0).hq(0, ym, .62, .55).vq(cb, B, p.kh, p.kv)
    c.C(cb + (W - V - cb)*.50, B, W - V - (W - V - cb)*.16, j*.42, W - V, j).L(h, j, 0)
    yi = p.xh*p.lerp(.33, .34, .36)
    c.L(h, yi, 0).L(W - V, yi, 0).C(W - V, yi - (yi - B - H)*.62, cb + (W-V-cb)*.60, B + H, cb + W*.035, B + H)
    c.hq(V*1.0, ym, .58, .55).vq(xs + W*.02, y2 - Hm, .60, .55).L(h, y2 - Hm, 0)
    return g


def ess(g, W, h, V, H, xl, xr, yt, yb, rt, lt, sp, th):
    """S construction shared by s, S, $ and section signs. h = height without overshoot"""
    p = g.p; T, B = h + p.ov, -p.ov; mx, my = W*.5, h*.505
    D = (math.cos(th), -math.sin(th)); N = (math.sin(th), math.cos(th))
    lo = (mx - N[0]*sp/2, my - N[1]*sp/2); hi = (mx + N[0]*sp/2, my + N[1]*sp/2)
    yu = T - (T - lo[1])*.485; yui = (T - H) - (T - H - hi[1])*.47
    yl = B + (hi[1] - B)*.485; yli = (B + H) + (lo[1] - B - H)*.47
    cu, cl = (xl + rt)/2 + W*.005, (lt + xr)/2 - W*.005
    kh, kv = p.kh, p.kv
    def into(c, x, pt, d, y0):
        c.C(x, y0 + (pt[1] - y0)*.60, pt[0] - d[0]*abs(pt[0]-x)*.52, pt[1] - d[1]*abs(pt[0]-x)*.52, *pt)
    def outof(c, pt, d, x, y1):
        c.C(pt[0] + d[0]*abs(pt[0]-x)*.52, pt[1] + d[1]*abs(pt[0]-x)*.52, x, y1 + (pt[1] - y1)*.60, x, y1)
    a, b = arc(cu, cu, T, H, V, rt, yt, yt - h*.10, .66, .50); d, e = arc(cl, cl, B, H, V, lt, yb, yb + h*.10, .66, .50)
    c = g.M(*a[3]); bk(c, a); c.hq(xl, yu, kh, kv)
    into(c, xl, lo, D, yu); outof(c, lo, D, xr - V, yli); c.vq(cl, B + H, kh, kv); fw(c, e, 2); c.L(*d[3]); bk(c, d); c.hq(xr, yl, kh, kv)
    U = (-D[0], -D[1]); into(c, xr, hi, U, yl); outof(c, hi, U, xl + V, yui); c.vq(cu, T - H, kh, kv); fw(c, b, 2); return c


@glyph('s')
def s(p):
    W = p.w(440)*.975; g = G(p, W, .48, .50); V = p.V*p.lerp(1, .98, .96); f = cterm(p) + p.lerp(-.012, -.005, .020)
    ess(g, W, p.xh, V, p.H*p.lerp(1, .97, .90), W*.03, W, p.xh + p.ov - p.xh*f, -p.ov + p.xh*f, W*.965, 0,
        p.V*p.lerp(1, .95, .74), math.radians(p.wd(27, 17, 13) + p.lerp(3, 0, -1))); return g


@glyph('t')
def t(p):
    W = p.w(296, 1.4) if not p.mono else p.w(440); V, H = p.V, p.H
    x = (W*.265 if not p.mono else W*.27) ; top = p.xh + p.lerp(150, 146, 134); r = p.lerp(112, 122, 148)
    x = min(x, W - V - 60); g = G(p, W, .22, .34); e_ = x + V
    cx = min(x + max(r*1.18, V + 58), W - 8); W = g.W = max(W, cx + H*.56) if p.rounded else W
    c = g.M(x, top).L(x, r, 0).vq(cx, 0, .62, .62).L(W, 0).L(W, H)
    c.L(cx + 4, H, 0).hq(e_, max(r + 6, H + 56), .62, .62).L(e_, top)
    g.rect(0, p.xh - H, W*.985, p.xh); g.stemx = x; return g


@glyph('f')
def f(p, long=False):
    W = p.w(306, 1.4) if not p.mono else p.w(460); V, H = p.V, p.H; T = ASC; r = p.lerp(130, 138, 158)
    x = W*.27; x = min(x, W - V - 58); g = G(p, W, .22, .16); e_ = x + V; cx = min(x + max(r*1.18, V + 58), W - 10); W = g.W = max(W, cx + H*.56) if p.rounded else W
    c = g.M(x, 0).L(x, T - r, 0).vq(cx, T, .62, .62).L(W, T).L(W, T - H).L(cx + 4, T - H, 0)
    c.hq(e_, min(T - r - 6, T - H - 56), .62, .62).L(e_, 0); g.rect(0, p.xh - H, W*.965 if not long else x + V*.5, p.xh, '1111' if not long else '1001'); return g


@glyph('uni017F')
def longs(p): return f(p, True)


@glyph('r')
def r(p):
    V, H = p.V, p.H
    if p.mono:
        W = 430 + p.lerp(0, 0, 24); g = G(p, W, 1, .7); x = W*.22
        stem(g, x, V, 0, p.xh, '0011'); g.rect(0, 0, W*.80, H); g.rect(0, p.xh - H, x + V*.5, p.xh, '1001')
    else: W = max(p.w(282, 1.2), V + H*1.3 if p.rounded else 0); g = G(p, W, 1, .10); x = 0; stem(g, 0, V, 0, p.xh)
    T = p.xh + 6; a = p.lerp(p.wd(70, 88, 90), 86, 92); X = W - x - V; h = x + V*.4; yi = T - H - p.lerp(150, 132, 96)
    c = g.M(h, p.xh - a, 0).L(x + V, p.xh - a, 0)
    e_ = min(.86, 1 - H*.54/X) if p.rounded else .86; q = e_/.86
    c.C(x + V + X*.20*q, p.xh - a + (T - p.xh + a)*.66, x + V + X*.48*q, T, x + V + X*e_, T).L(W, T).L(W, T - H*1.04)
    c.L(x + V + X*(e_ - .02), T - H*1.04, 0).C(x + V + X*.34*q, T - H*1.04, x + V, yi + (T - H - yi)*.56, x + V, yi).L(h, yi, 0)
    return g


@glyph('k')
def k(p):
    W = p.w(462, 2); V = p.V; g = G(p, W, 1, .14); stem(g, 0, V, 0, ASC); legs(g, W, V, p.xh, V*.94, p.H); return g


def legs(g, W, V, h, t, H, jy=.30, wide=.985):
    """arm and leg of k and K; the leg ends on the centre line of the arm"""
    p = g.p; w = t*1.32; x0 = V*.5; y0 = h*jy; E_ = W*wide
    for _ in range(9): w = min(hws(p, t*.95, E_ - x0, h - y0), W*.48)
    xt = E_ - w; sl = (E_ - x0)/(h - y0); xs_ = V*.8
    g.poly([(xs_, y0 + (xs_ - x0)/sl), (xs_, y0 + (xs_ - x0 + w)/sl), (xt, h), (E_, h)], '0011')
    ya = h*(jy + .30); xa = x0 + (ya - y0)*sl - w*.45; wl = w*1.02
    for _ in range(6): wl = min(hws(p, t, xa + wl - W, ya), W*.50)
    xf = W - wl; k = (xa - xf)/ya                       # leg: x = xf + k*y
    def meet(xs):
        y = (xs - x0 + w*.5 + y0*sl)/(sl - k); return (xs + k*y, y)
    g.poly([(xf, 0), (W, 0), meet(W), meet(xf)], '1100')


def apex(g, c, y, b, up):
    """rounded styles: fills the dip between two round feet that share one apex"""
    if g.p.rounded:
        y0, y1 = (y, y + b*.6) if up else (y - b*.6, y); g.rect(c - b*.22, y0, c + b*.22, y1, '0000')


def vee(g, x0, x1, h, t, ap=.90, r='1111', hw_=None, up=1):
    """v shape between x0 and x1; up=-1 when the caller flips it"""
    p = g.p; c = (x0 + x1)/2; a = b_ = hw_ or t*1.1; sk = p.sk*up
    if not hw_:
        for _ in range(9):
            f = (a + b_)/2*ap; D = c - f/2 - x0; a = t*math.hypot(-D + sk*h, h)/h; b_ = t*math.hypot(D + sk*h, h)/h
    w = (a + b_)/2; b = w*ap
    diag(g, c - b/2, 0, x0, h, b, a, r); diag(g, c - b/2, 0, x1 - b_, h, b, b_, r)
    apex(g, c, 0, b, True)
    return w


@glyph('v')
def v(p): W = p.w(482, 1.9); g = G(p, W, .12, .12); vee(g, 0, W, p.xh, p.V*p.lerp(1, .97, .90), p.lerp(1.1, .98, .88)); return g


@glyph('y')
def y(p):
    W = p.w(482, 1.9); V, H = p.V, p.H; g = G(p, W, .12, .12); xh = p.xh; t = V*p.lerp(1, .97, .90); c = W/2; w = t*1.1
    ap = p.lerp(1.1, .98, .88); a = w
    for _ in range(9): b = (a + w)/2*ap; a = hws(p, t, b/2 - c, xh); w = hws(p, t, c - b/2, xh)
    b = (a + w)/2*ap; diag(g, c - b/2, 0, 0, xh, min(b, w), a, '0011')
    sl = (W - w - (c - b/2))/xh; D = DESC; yk = D + p.lerp(120, 128, 150)
    xk = c - b/2 + sl*yk; xe = max(W*.055, 0); cx = xk - p.lerp(76, 48, 34)
    # right stroke runs through the baseline and bends into a short flat tail
    q = g.M(W - w, xh).L(W, xh).L(xk + w, yk, 0)
    ye = min(yk + p.lerp(14, 30, 48), 0); yc = D + H + p.lerp(52, 28, 4); ci = cx - p.lerp(6, 26, 60)
    q.C(xk + w - sl*70, yk - 72*1.05, cx + w*p.lerp(1.3, .55, .55), D, cx - 6, D).L(xe, D).L(xe, D + H).L(ci, D + H, 0)
    q.C(ci + p.lerp(36, 40, 50), D + H, xk + sl*(yc - yk), yc, xk + sl*(ye - yk), ye); return g


def double_v(p, W, h, V, apex_h):
    g = G(p, W, .14, .14); w = V; ap = p.lerp(1.1, .98, .90)
    for _ in range(12): w = hwid(V, W/4 - w/4, h)
    x1 = W/4 + w/4; l_, r_ = hws(p, V, w/4 - W/4, h), hws(p, V, W/4 - w/4, h); b = max(l_, r_)*ap        # all four strokes run parallel
    for f_, o_, i_ in ((lambda x: x, l_, r_*ap), (lambda x: W - x, r_, l_*ap)):          # outer and inner stroke, flush with the outside of each corner
        k = min(o_, b); g.poly([(f_(x), y) for x, y in [(x1 - b/2, 0), (x1 - b/2 + (b if not p.sk else k), 0), (o_, h), (0, h)]])
        g.poly([(f_(x), y) for x, y in [(x1 + b/2 - i_, 0), (x1 + b/2, 0), (W/2 - b/2 + i_, apex_h), (W/2 - b/2, apex_h)]])
    apex(g, x1, 0, b, True); apex(g, W - x1, 0, b, True); apex(g, W/2, apex_h, b, False)
    return g


@glyph('w')
def w(p):
    W = p.w(742, 3.7) if not p.mono else 556
    return double_v(p, W, p.xh, p.dense(W, 4, share=.70 if not p.mono else .78)*p.lerp(1, .97, .94), p.xh if not p.mono else p.xh*.80)


@glyph('x')
def x(p):
    W = p.w(474, 2); g = G(p, W, .12, .12); t = p.V*p.lerp(1, .97, .90); a = b = t*1.2; i_ = W*.012
    for _ in range(9): a = min(hws(p, t, W - a, p.xh), W*.47); b = min(hws(p, t, b - W, p.xh), W*.47)
    diag(g, 0, 0, W - a - i_, p.xh, a); diag(g, W - b, 0, i_, p.xh, b); return g


@glyph('z')
def z(p): W = p.w(428, 1.6); return zed(p, W, p.xh, p.V, p.H)


def zed(p, W, h, V, H):
    g = G(p, W, .50, .50); w = V*1.2; i_ = W*.022; R = W - i_*.4
    for _ in range(9): w = min(hws(p, V*.98, R - w, h - 2*H), W*.52)
    g.rect(i_, h - H, R, h); g.rect(0, 0, W, H)
    k = .5; u, v_ = H*.146, H*.854                      # rounded: touch the round bar ends at a tangent
    g.poly([(H*.5, H*k), (w, H*k), (w, H), (R - u, h - v_), (R - H*.5, h - H*k), (R - w, h - H*k), (R - w, h - H), (u, v_)] if p.rounded else
           [(0, H*k), (w, H*k), (w, H), (R, h - H), (R, h - H*k), (R - w, h - H*k), (R - w, h - H), (0, H)], '0'*8)
    return g


# ---------------------------------------------------------------- capitals
def cap(p, w0, n=2): return p.w(w0, n, True)


@glyph('H')
def H_(p):
    W = cap(p, 562); g = G(p, W); V, H = p.VC, p.HC; stem(g, 0, V, 0, CH); stem(g, W - V, V, 0, CH)
    y0 = CH*.512 - H/2; g.rect(V*.5, y0, W - V*.5, y0 + H, '0000'); return g


@glyph('I')
def I(p):
    V, H = p.VC, p.HC
    if p.mono:
        W = 430 + p.lerp(0, 0, 24); g = G(p, W); g.rect(0, 0, W, H); g.rect(0, CH - H, W, CH)
        stem(g, W/2 - V/2, V, H*.5, CH - H*.5, '0000'); return g
    g = G(p, V); stem(g, 0, V, 0, CH); return g


@glyph('E')
def E(p, F=False):
    W = cap(p, 462 if not F else 446, 1.5); g = G(p, W, 1, .50 if not F else .30); V, H = p.VC, p.HC
    stem(g, 0, V, 0, CH, '1111' if F else '1011'); g.rect(V*.5, CH - H, W*.985, CH, '0110')
    y0 = CH*.513 - H/2 if not F else CH*.478 - H/2
    g.rect(V*.5, y0, W*.945, y0 + H, '0110')
    if not F: g.rect(V*.5, 0, W, H, '0110')
    return g


@glyph('F')
def F(p): return E(p, True)


@glyph('L')
def L(p):
    W = cap(p, 430, 1.4); g = G(p, W, 1, .32); stem(g, 0, p.VC, 0, CH, '1011'); g.rect(p.VC*.5, 0, W, p.HC, '0110'); return g


@glyph('T')
def T(p):
    W = cap(p, 556, 1.5); g = G(p, W, .32, .32); V, H = p.VC, p.HC
    g.rect(0, CH - H, W, CH); stem(g, (W - V)/2, V, 0, CH - H*.5, '1100'); return g


def pbowl(g, W, V, H, y0, y1, Vr=None, st=.5):
    """bowl with straight arms: P, R, B, D"""
    p = g.p; Vr = Vr or V*1.02; m = (y0 + y1)/2; r = (y1 - y0)/2; h = V*st
    xs = max(V*1.05, W - max(r*p.wd(.88, 1.02, 1.12), (W - V)*.40)); xi = max(V*1.05, min(xs + V*.30, W - Vr - (r - H)*1.10))
    c = g.M(h, y1, 0).L(xs, y1, 0).hq(W, m, p.kh, p.kv).vq(xs, y0, p.kh, p.kv).L(h, y0, 0)
    c.L(h, y0 + H, 0).L(xi, y0 + H, 0).hq(W - Vr, m, p.kh, p.kv).vq(xi, y1 - H, p.kh, p.kv).L(h, y1 - H, 0); return c


@glyph('P')
def P_(p):
    W = cap(p, 520); g = G(p, W, 1, .42); stem(g, 0, p.VC, 0, CH); pbowl(g, W, p.VC, p.HC, CH*p.lerp(.425, .415, .385), CH); return g


@glyph('B')
def B(p):
    W = cap(p, 540); g = G(p, W, 1, .52); V, H = p.VC*.99, p.HC; stem(g, 0, p.VC, 0, CH, '1011'[0]+'0'+'0'+'1')
    Hm = H*p.lerp(1, .96, .86); ym = CH*.522
    pbowl(g, W*.945, V, H, ym - Hm/2, CH); pbowl(g, W, V, H, 0, ym + Hm/2); return g


@glyph('R')
def R(p):
    W = cap(p, 548); g = G(p, W, 1, .24); V, H = p.VC, p.HC; stem(g, 0, V, 0, CH); y0 = CH*p.lerp(.435, .428, .405)
    bw = W*.965; pbowl(g, bw, V, H, y0, CH); w = V*1.15; xt = W*.44
    for _ in range(6): w = hws(p, V*.98, w + xt - W, y0 + H)
    xt = min(W*.45, W - w*1.35); g.poly([(W - w, 0), (W, 0), (xt + w, y0 + H*.5), (xt, y0 + H*.5)], '1100'); return g


@glyph('D')
def D(p):
    W = cap(p, 592); g = G(p, W, 1, .58); V, H = p.VC, p.HC; stem(g, 0, V, 0, CH, '1001')
    r = p.kh; m = CH/2; h = V*.5; xs = V + (W - V)*.36; xi = V + (W - 2*V)*p.lerp(.375, .39, .36); Vr = V*1.02
    c = g.M(h, CH, 0).L(xs, CH, 0).hq(W, m, p.kh, p.kv).vq(xs, 0, p.kh, p.kv).L(h, 0, 0).L(h, H, 0).L(xi, H, 0)
    c.hq(W - Vr, m, p.kh, p.kv).vq(xi, CH - H, p.kh, p.kv).L(h, CH - H, 0); return g


@glyph('O')
def O(p): W = cap(p, 706); g = G(p, W, .58, .58); g.ring(0, -p.ov, W, CH + p.ov, p.VC*1.03, p.HC); return g


@glyph('Q')
def Q(p):
    g = O(p); W, V = g.W, p.VC; yb, yt = -CH*.075, CH*p.lerp(p.wd(.066,.118,.131), p.wd(.085,.138,.152), p.wd(.115,.175,.19)) if not p.mono else CH*p.lerp(.27, .205, .14); dx = (yt - yb)*p.lerp(.80, .72, .55); w = hws(p, V*p.lerp(1, .96, .92), -dx, yt - yb)
    if p.mono: dx *= .85
    yl = yt - CH*p.lerp(0, 0, .11) if p.mono else yt
    g.poly([(W - w, yb), (W, yb), (W - dx, yt), (W - w - dx*(yl - yb)/(yt - yb), yl)]); return g


def capterm(p): return p.lerp(.262, .272, .300) + (-.012 if p.text else 0)


@glyph('C')
def C(p):
    W = cap(p, 664)*.965; V, H = p.VC*1.03, p.HC; T, B = CH + p.ov, -p.ov; g = G(p, W, .58, .44); f = capterm(p)
    cx = W*.525; open_round(g, W, W, V, H, T, B, cx, cx + W*p.lerp(0, .004, .01), T - CH*f, B + CH*f); return g


@glyph('G')
def G_(p):
    W = cap(p, 692)*.98; V, H = p.VC*1.03, p.HC; T, B = CH + p.ov, -p.ov; g = G(p, W, .58, .68); yt = T - CH*capterm(p)
    R_ = W*.955; cx = W*.515; ci = cx + W*p.lerp(0, .004, .01); yb = CH*.498; xb = W*p.lerp(.55, .555, .53); yi = min(CH*.33, yb - H - 2)
    a, b = arc(cx, ci, T, H, V, R_, yt, CH/2, p.kh, p.kv)
    c = g.M(*a[3]); bk(c, a); c.hq(0, CH/2, p.kh, p.kv).vq(cx, B, p.kh, p.kv).hq(W, CH*.345, p.kh, p.kv)
    c.L(W, yb).L(xb, yb).L(xb, yb - H).L(W - V, yb - H, 0).L(W - V, yi, 0).vq(ci, B + H, p.kh, p.kv).hq(V, CH/2, p.kh, p.kv)
    c.vq(ci, T - H, p.kh, p.kv); fw(c, b, 2); return g


@glyph('S')
def S(p):
    W = cap(p, 576)*.955; g = G(p, W, .50, .52); f = capterm(p) - .012; V = p.VC*p.lerp(1, .99, .97)
    ess(g, W, CH, V, p.HC, W*.03, W, CH + p.ov - CH*f, -p.ov + CH*f, W*.965, 0, p.VC*p.lerp(1, .97, .86),
        math.radians(p.wd(28, 19, 14) + p.lerp(3, 0, -1))); return g


@glyph('U')
def U(p):
    W = cap(p, 560); g = G(p, W, .96, .96); V, H = p.VC, p.HC; ys = CH*p.wd(.29, .365, .34); B = -p.ov
    c = g.M(0, CH).L(0, ys, 0).vq(W/2, B, p.kh, p.kv).hq(W, ys, p.kh, p.kv).L(W, CH).L(W - V, CH).L(W - V, ys, 0)
    c.vq(W/2, B + H, p.kh, p.kv).hq(V, ys, p.kh, p.kv).L(V, CH); return g


@glyph('J')
def J(p):
    W = cap(p, 440, 1.8); g = G(p, W, .34, .96); V, H = p.VC, p.HC; ys = CH*.30; B = -p.ov; yt = CH*p.lerp(.245, .25, .275); cx = W*.475
    c = g.M(W, CH).L(W, ys, 0).vq(cx, B, p.kh, p.kv).hq(0, yt, .56, .56, r=2).L(V*.98, yt).vq(cx + W*.01, B + H, .55, .55)
    c.hq(W - V, ys, p.kh, p.kv).L(W - V, CH); return g


@glyph('K')
def K(p):
    W = cap(p, 594); g = G(p, W, 1, .14); stem(g, 0, p.VC, 0, CH); legs(g, W, p.VC, CH, p.VC*.96, p.HC, jy=.285, wide=.975); return g


@glyph('A')
def A(p):
    W = cap(p, 652, 1.9); g = G(p, W, .16, .16); V, H = p.VC, p.HC; w = vee(g, 0, W, CH, V*p.lerp(1, .97, .92), p.lerp(1.1, 1.02, .98), up=-1)
    g.flipy(CH); yb = CH*p.lerp(.262, .245, .205); s_ = (W/2 - w/2)/CH; xi = yb*s_ + w*.5
    g.rect(xi, yb, W - xi, yb + H*.96, '0000'); return g


@glyph('V')
def V_(p): W = cap(p, 646, 1.9); g = G(p, W, .14, .14); vee(g, 0, W, CH, p.VC*p.lerp(1, .97, .92), p.lerp(1.1, 1.02, .98)); return g


@glyph('W')
def W_(p):
    W = cap(p, 944, 3.7) if not p.mono else 560
    return double_v(p, W, CH, p.dense(W, 4, True, .70 if not p.mono else .78)*p.lerp(1, .97, .95), CH if not p.mono else CH*.70)


@glyph('X')
def X(p):
    W = cap(p, 624); g = G(p, W, .16, .16); t = p.VC*p.lerp(1, .98, .93); a = b = t; i_ = W*.022
    for _ in range(9): a = min(hws(p, t, W - a, CH), W*.47); b = min(hws(p, t, b - W, CH), W*.47)
    diag(g, 0, 0, W - a - i_, CH, a); diag(g, W - b, 0, i_, CH, b); return g


@glyph('Y')
def Y(p):
    W = cap(p, 624, 1.9); g = G(p, W, .12, .12); V = p.VC; yj = CH*.40; t = V*p.lerp(1, .98, .93); D = (W - V)/2
    a = hws(p, t, -D, CH - yj); b = hws(p, t, D, CH - yj); q = (W - a - b)/2; ym = CH - q*(CH - yj)/D; xm = a + q
    stem(g, D, V, 0, yj + V*.25, '1100')
    for s_, w, x_ in ((0, a, xm), (1, b, W - xm)):
        f_ = (lambda x: W - x) if s_ else (lambda x: x)
        g.poly([(f_(u), v) for u, v in [(D, yj), (D + V, yj), (x_, ym), (w, CH), (0, CH)]], '00011')
    return g


@glyph('Z')
def Z(p): W = cap(p, 566, 1.7); return zed(p, W, CH, p.VC, p.HC)


@glyph('M')
def M(p):
    W = cap(p, 706, 2.6) if not p.mono else 520; V = p.dense(W, 3.4, True, .74 if not p.mono else .80); g = G(p, W, .97, .97)
    stem(g, 0, V, 0, CH); stem(g, W - V, V, 0, CH); yv = CH*(0 if not p.mono else .34)
    w = V*1.1; c_ = W/2; t = V*p.lerp(1, .95, .86); h = CH - yv
    for _ in range(9): w = hwid(t, c_ - w*.45, h)
    b_ = w*.92; D = c_ - w*.45; l_, r_ = hws(p, t, -D, h), hws(p, t, D, h); k = max(1, V/l_)
    for s_, u in ((0, l_), (1, r_)):
        o_ = b_*u/r_; w = u*k; f_ = (lambda x: W - x) if s_ else (lambda x: x)
        g.poly([(f_(a), b) for a, b in [(c_ - b_/2, yv), (c_ - b_/2 + o_, yv), (w, CH), (V*.5, CH), (V*.5, CH - V*.5*(CH - yv)/(c_ - b_/2))]], '11100')
    apex(g, c_, yv, b_, True)
    return g


@glyph('N')
def N(p):
    W = cap(p, 578, 2.2); V = p.dense(W, 2.5, True, .74); g = G(p, W, .97, .97); stem(g, 0, V, 0, CH); stem(g, W - V, V, 0, CH)
    w = V*1.15
    for _ in range(9): w = hws(p, V*.98, w - W, CH)
    k = CH/(W - w)*V*.5; g.poly([(W - w, 0), (W - V*.5, 0), (W - V*.5, k), (w, CH), (V*.5, CH), (V*.5, CH - k)], '100100'); return g


# ---------------------------------------------------------------- figures (tabular width by default sits in build)
def fig(p, w0=520, n=2):
    return p.w(w0, n, True) if not p.mono else p.w(w0*.97, n)


@glyph('zero')
def zero(p): W = fig(p, 556); g = G(p, W, .60, .60); g.ring(0, -p.ov, W, CH + p.ov, p.VC, p.HC); return g


@glyph('one')
def one(p):
    V, H = p.VC, p.HC; W = p.w(286, 1, True) if not p.mono else 430; g = G(p, W, .30, 1.0)
    x_ = W - V if not p.mono else W*.5 - V*.5 + 10
    stem(g, x_, V, 0, CH, '1111' if not p.mono else '0011')
    xl = 0 if not p.mono else 12
    # flag: a diagonal band whose top edge runs into the head of the stem
    d_ = p.lerp(150, 112, 92)*p.wd(.9, 1, 1); m = d_/(x_ - xl); t = H*p.lerp(1.06, 1.0, .84)*math.hypot(1, m)
    g.poly([(xl, CH - d_ - t), (x_ + V*.5, CH - t + m*V*.5), (x_ + V*.5, CH), (x_, CH), (xl, CH - d_)], '10001')
    if p.mono: g.rect(0, 0, W, H)
    return g


@glyph('two')
def two(p):
    W = fig(p, 516); V, H = p.VC, p.HC; T_ = CH + p.ov; g = G(p, W, .50, .50); R_ = W*.955; yt = CH*p.lerp(.715, .70, .665); yr = T_ - CH*p.lerp(.272, .280, .295)
    x0 = W*.03; cx = (x0 + R_)*.51; e1 = (V*1.30 + W*p.lerp(.0, .03, .03), H); e0 = (0, H*p.lerp(1.2, 1.02, .82))
    c = g.M(x0, yt).vq(cx, T_, .56, .58).hq(R_, yr, p.kh, p.kv)
    c.C(R_, yr - (yr - H)*.36, e1[0] + (R_ - e1[0])*.50, H + (yr - H)*.36, *e1).L(W, H).L(W, 0).L(0, 0).L(*e0, 1)
    yi = yr - H*.08
    c.C((R_ - V)*p.lerp(.48, .38, .36), e0[1] + (yi - e0[1])*p.lerp(.375, .395, .40), R_ - V, yi - (yi - e0[1])*.36, R_ - V, yi)
    c.vq(cx, T_ - H, p.kh, p.kv).hq(x0 + V*.98, yt, .55, .55, r=2); return g


@glyph('three')
def three(p):
    W = fig(p, 532); V, H = p.VC, p.HC; T_, B_ = CH + p.ov, -p.ov; g = G(p, W, .46, .54)
    Hm = H*p.lerp(1, .95, .84); ym = CH*.525; Ru = W*.945; x0 = W*.035; xb = W*p.lerp(.33, .32, .29); yt = CH*p.lerp(.75, .735, .695); yb = CH*p.lerp(.235, .245, .285)
    y1, y0 = ym - Hm/2, ym + Hm/2; cx = W*.485; xj = W*.50
    mu = (T_ + y1)/2 + 4; c = g.M(x0, yt).vq(cx, T_, .55, .56).hq(Ru, mu, p.kh, p.kv).vq(xj, y1, p.kh, p.kv).L(xb, y1, 1).L(xb, y0, 1)
    mi = (T_ - H + y0)/2; c.L(xj, y0, 0).hq(Ru - V, mi, p.kh, p.kv).vq(cx, T_ - H, p.kh, p.kv).hq(x0 + V*.98, yt, .54, .54, r=2)
    ml = (y0 + B_)/2 - 4; c = g.M(0, yb).vq(cx, B_, .55, .56).hq(W, ml, p.kh, p.kv).vq(xj, y0, p.kh, p.kv).L(xb, y0, 1).L(xb, y1, 1)
    mj = (y1 + B_ + H)/2; c.L(xj, y1, 0).hq(W - V, mj, p.kh, p.kv).vq(cx, B_ + H, p.kh, p.kv).hq(V*.98, yb, .54, .54, r=2); return g


@glyph('four')
def four(p):
    W = fig(p, 558, 1.8); V, H = p.VC, p.HC; g = G(p, W, .34, .34); x_ = W*p.wd(.60, .655, .665) if p.wght < 900 else W*p.wd(.50, .55, .58); yb = CH*p.lerp(.225, .215, .20)
    stem(g, x_, V, 0, CH, '1111'); yl = yb + H; xt = x_ - V*p.lerp(.05, .12, .05); sl = (xt - 0)/(CH - yl); hw = hws(p, V*p.lerp(1, .94, .80), xt, CH - yl)
    xi = lambda y: (y - yl)*sl + hw; xm = x_ + V*.5; ye = min(yl + (xm - hw)/sl, CH*.97)
    g.rect(min(V*.5, max(xi(yb), 1) - 3) if p.rounded else 0, yb, W, yb + H, '0110')
    g.poly([(0, yb), (max(xi(yb), 1), yb), (max(xi(yb), 1), yb + 1), (xm, ye), (xm, CH), (xt, CH), (0, yl)], '1000011')
    return g


@glyph('five')
def five(p):
    W = fig(p, 528); V, H = p.VC, p.HC; B_ = -p.ov; g = G(p, W, .48, .54); xs = W*.105; top = CH*p.lerp(.645, .655, .675); yb = CH*p.lerp(.225, .235, .275)
    ye = CH*p.lerp(.440, .400, .400); sw = V*p.lerp(1, .95, .84); g.rect(xs + sw*.5, CH - H, W*.925, CH, '0110')
    g.poly([(xs - W*.045, ye), (xs - W*.045 + sw, ye), (xs + sw, CH), (xs, CH), (xs - W*.0225, (CH + ye)/2)], '11110')
    m_ = (top + B_)/2; cx = W*.485; xj = xs - W*.045 + sw*.6; yo = CH*p.lerp(.50, .515, .56); tI = top - H
    c = g.M(0, yb).vq(cx, B_, .55, .56).hq(W, m_, p.kh, p.kv).vq(cx + W*.015, top, p.kh, p.kv)
    c.C(cx - (cx - xj)*.42, top, xj + (cx - xj)*.22, yo + (top - yo)*.52, xj, yo).L(xj, ye, 0).L(xj + sw*.4, ye, 1)
    c.C(xj + sw*.4 + (cx - xj - sw*.4)*.18, ye + (tI - ye)*.66, cx - (cx - xj - sw*.4)*.45, tI, cx, tI)
    c.hq(W - V, (tI + B_ + H)/2, p.kh, p.kv).vq(cx, B_ + H, p.kh, p.kv).hq(V*.98, yb, .54, .54, r=2); return g


@glyph('six')
def six(p):
    # back and head follow the zero; the bowl is a round of its own whose shoulder leaves the back stroke
    W = fig(p, 546); V, H = p.VC, p.HC; T_, B_ = CH + p.ov, -p.ov; g = G(p, W, .58, .54); yb = CH*p.lerp(.605, .620, .634)
    m_ = (yb + B_)/2; Hm = H*p.lerp(1, .95, .86); mi = (yb - Hm + B_ + H)/2; ml = mi + CH*p.lerp(.012, .018, .012); mu = ml + CH*p.lerp(.02, .05, .09); mo = mu + CH*p.lerp(.07, .06, .05)
    ci = W*.505; cx = W*p.lerp(.505, .515, .535); x0 = V*p.lerp(.08, .58, .66); q = ((x0, ml), (x0, ml + (yb - ml)*p.kv), (cx - (cx - x0)*p.kh, yb), (cx, yb)); lo, hi = 0, 1
    for _ in range(40):                                  # the shoulder starts where its round crosses the edge of the stroke
        t = (lo + hi)/2; lo, hi = (t, hi) if bez(q, t)[0] < V else (lo, t)
    s = split(q, t)[1]; kl = p.kv + (1 - p.kv)*.12
    c = g.M(V*.5, s[0][1], 0).L(*s[0], 0).C(*s[1], *s[2], *s[3])
    c.hq(W, m_, p.kh, p.kv).vq(W*.505, B_, p.kh, p.kv).hq(0, mu, p.kh, kl).L(V*.5, mu, 0).L(V*.5, ml, 0).L(V, ml, 0)
    c.vq(ci, B_ + H, p.kh, p.kv).hq(W - V, mi, p.kh, p.kv).vq(ci, yb - Hm, p.kh, p.kv).hq(V, ml, p.kh, p.kv).L(V*.5, ml, 0)
    xt = W*.955; yt = T_ - CH*(p.lerp(.205, .222, .280) + (p.lerp(0, .006, .012)*p.wd(0, 1, 1) if p.rounded else 0)); cc = W*.51
    c = g.M(0, mu, 0).L(0, mo, 0).vq(cc, T_, p.kh + .03, kl + .01).hq(xt, yt, .56, .56, r=2).L(xt - V*.98, yt).vq(cc, T_ - H, .56, .56).hq(V, mo, p.kh + .025, kl + .01).L(V, ml - 10, 0).L(V*.5, ml - 10, 0)
    return g


@glyph('nine')
def nine(p): return six(p).turn(CH)


@glyph('seven')
def seven(p):
    W = fig(p, 494, 1.6); V, H = p.VC, p.HC; g = G(p, W, .40, .22); w_ = V*1.05; xb = W*.20
    for _ in range(9): w_ = hws(p, V*.99, W - w_ - xb, CH)
    if p.rounded: return seven_r(p, g, W, V, H, xb, w_)
    g.rect(0, CH - H, W, CH, '1011'); g.poly([(xb, 0), (xb + w_, 0), (W, CH - H*.98), (W, CH - H*.70), (W - w_*1.0, CH - H*.5)], '11000'); return g


def seven_r(p, g, W, V, H, xb, w_):
    r = H/2; cx, cy = W - r, CH - r; x0 = xb + w_; g.rect(0, CH - H, W, CH, '1111')
    a = math.atan2(cy, cx - x0) - math.asin(r/math.hypot(cx - x0, cy)); q = (cx + r*math.sin(a), cy - r*math.cos(a))
    g.poly([(xb, 0), (x0, 0), q, (cx, cy), (W - w_, cy)], '11000'); return g


@glyph('eight')
def eight(p):
    W = fig(p, 546); V, H = p.VC, p.HC; g = G(p, W, .52, .52); Hm = H*p.lerp(1, .95, .82); ym = CH*.53; i_ = W*.045
    g.ring(i_, ym - Hm/2, W - i_, CH + p.ov, V*.97, 1) if False else None
    for x0, x1, y0, y1, hb, ht in ((i_, W - i_, ym - Hm/2, CH + p.ov, Hm, H), (0, W, -p.ov, ym + Hm/2, H, Hm)):
        g.oval(x0, y0, x1, y1); g.oval(x0 + V, y0 + hb, x1 - V, y1 - ht, True)
    return g


# ---------------------------------------------------------------- stylistic alternates
@glyph('a.ss01')
def a_single(p):
    W = p.w(490); g = G(p, W, 1, .58); bowl(g, W, p.V, p.xh, 0); stem(g, 0, p.V, 0, p.xh); return g.flipx()


@glyph('l.ss02')
def l_tail(p):
    if p.mono: return l(p)
    V, H = p.V, p.H; W = V + p.w(118, .4); r = max(p.lerp(104, 112, 150), H + 30); g = G(p, W, 1, .30); cx = min(max(r*1.12, V + 58), W - 6)
    c = g.M(0, ASC).L(0, r, 0).vq(cx, 0, .60, .60).L(W, 0).L(W, H).L(cx + 4, H, 0).hq(V, max(r + 8, H + 56), .60, .60).L(V, ASC); return g
