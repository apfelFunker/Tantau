"""Tantau punctuation, currency, mathematics, arrows, accents and special letters."""
import math
from engine import *
from letters import *
from letters import doty, GL, glyph, cap, fig, bowl, arch, stem, diag, vee, zed, ess, pbowl, capterm

FIG = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']


def center(p, g, adv=None):
    """in the mono cut every glyph is centred by the build; nothing to do here"""
    return g


def dotd(p): return p.V*p.lerp(1.65, 1.30, 1.12)


@glyph('period')
def period(p): d = dotd(p); g = G(p, d, .85, .85); g.dot(d/2, d/2 - 1, d); return g


def comma_at(g, cx, top, d, p, tail=None):
    """round head, leaning tail; tail = how far it reaches below the head"""
    old = p.lerp(66, 74, 92); q = old if tail is None else tail; k = q/old
    w = p.lerp(.70, .60, .52)*d; h = d + q; e = d*.42 + p.lerp(8, 10, 14)*(1 + (k - 1)*1.6)
    g.dot(cx, top - d/2, d)
    x1 = cx + d/2; n_ = math.hypot(1, p.sk); xo = cx + d/2*n_; yo = top - d/2 - d/2*p.sk/n_  # where the slant touches the round head
    c = g.M(x1 - w, top - d*.55, 0).L(xo, yo, 0)
    c.C(xo, yo - (h - d*.5)*(.42 - .6*p.sk), x1 - d*.16, top - h*.80, x1 - e, top - h, 1)
    c.L(x1 - e - w*.62, top - h, 1)
    c.C(x1 - w - d*.02, top - h*.86, x1 - w, top - d*.80, x1 - w, top - d*.55)
    return c.end()


def tail(p): return p.lerp(108, 138, 152)


@glyph('comma')
def comma(p): d = dotd(p); g = G(p, d, .85, .85); comma_at(g, d/2, d - 1, d, p, tail(p)); return g


@glyph('colon')
def colon(p): d = dotd(p); g = G(p, d, .95, .95); g.dot(d/2, d/2 - 1, d); g.dot(d/2, p.xh - d/2 - 6, d); return g


@glyph('semicolon')
def semicolon(p): d = dotd(p); g = G(p, d, .95, .95); comma_at(g, d/2, d - 1, d, p, tail(p)); g.dot(d/2, p.xh - d/2 - 6, d); return g


@glyph('ellipsis')
def ellipsis(p):
    d = dotd(p); st = d + p.lerp(112, 104, 60)*(p.wd(.7, 1, 1.15)); W = 2*st + d
    if p.mono: d = min(d, 132); st = 200 - 6; W = 2*st + d
    g = G(p, W, .9, .9); [g.dot(d/2 + i*st, d/2 - 1, d) for i in range(3)]; return g


@glyph('periodcentered')
def pcent(p): d = dotd(p); g = G(p, d, .9, .9); g.dot(d/2, CH*.40, d); return g


@glyph('bullet')
def bullet(p): d = p.lerp(170, 206, 270)*p.wd(.82, 1, 1.1); g = G(p, d, .9, .9); g.dot(d/2, CH*.42, d); return g


def bang(p, turn=False):
    d = dotd(p)*1.02; V = p.VC*1.06; g = G(p, d, 1, 1); a = (d - V)/2; b = V*p.lerp(.0, .11, .13)
    g.poly([(a + b, d + p.lerp(96, 84, 52)), (d - a - b, d + p.lerp(96, 84, 52)), (d - a, CH), (a, CH)]); g.dot(d/2, d/2 - 1, d)
    return g.turn(p.xh) if turn else g


GL['exclam'] = lambda p: bang(p); GL['exclamdown'] = lambda p: bang(p, True)


@glyph('question')
def question(p):
    W = p.w(434, 1.8, True); V, H = p.VC, p.HC; g = G(p, W, .44, .44); T_ = CH + p.ov; d = dotd(p)*1.02
    yt = CH*p.lerp(.755, .74, .72); cx = W*.49; xs = W*.47 - V/2; yb = d + p.lerp(96, 84, 52); yr = CH*p.lerp(.74, .735, .725)
    v = V/2; h = H/2
    g.stroke((v, yt), [('C', (v, yt + (T_ - h - yt)*.57), (cx - (cx - v)*.56, T_ - h), (cx, T_ - h)), ('C', (cx + (W - v - cx)*p.kh, T_ - h), (W - v, yr + (T_ - h - yr)*p.kv), (W - v, yr)),
             ('C', (W - v, yr - (yr - yb)*.46), (xs + v, yb + (yr - yb)*.50), (xs + v, yb))], V, H, (2, 2))
    g.dot(xs + V/2, d/2 - 1, d); return g


@glyph('questiondown')
def qdown(p): return question(p).turn(p.xh)


def tick(g, x, w, top, h): g.poly([(x + w*.14, top - h), (x + w*.86, top - h), (x + w, top), (x, top)])


@glyph('quotesingle')
def qs(p): w = p.V*p.lerp(1.15, 1.04, .92); g = G(p, w, .9, .9); tick(g, 0, w, CH + 14, 256); return g


@glyph('quotedbl')
def qd(p):
    w = p.V*p.lerp(1.15, 1.04, .92); a = p.lerp(96, 74, 48)*p.wd(.75, 1, 1.2); g = G(p, 2*w + a, .9, .9)
    tick(g, 0, w, CH + 14, 256); tick(g, w + a, w, CH + 14, 256); return g


def curly(p, n, top, turn, tl=None):
    tl = tl or p.lerp(92, 110, 112)
    d = dotd(p)*p.lerp(1, .98, .92); a = p.lerp(76, 52, 32)*p.wd(.75, 1, 1.2); g = G(p, n*d + (n-1)*a, .80, .80)
    for i in range(n): comma_at(g, d/2 + i*(d + a), top, d, p, tl)
    if turn: h = 2*top - (d + tl); g.turn(h)
    return g


GL['quoteright'] = lambda p: curly(p, 1, CH + 14, 0); GL['quoteleft'] = lambda p: curly(p, 1, CH + 14, 1)
GL['quotedblright'] = lambda p: curly(p, 2, CH + 14, 0); GL['quotedblleft'] = lambda p: curly(p, 2, CH + 14, 1)
GL['quotesinglbase'] = comma; GL['quotedblbase'] = lambda p: curly(p, 2, dotd(p) - 1, 0, tail(p))


def guil(p, n, right, y=None):
    y = p.xh/2 if y is None else y; h = 176; w = 108*p.wd(.72, 1, 1.2); V = p.V*p.lerp(1, .92, .74); t = hwid(V, w, h)
    s_ = -1 if right else 1; u, l_ = t*lean(p, s_*w, h), t*lean(p, -s_*w, h); t = (u + l_)/2; yi = y + h*(l_ - u)/(2*w); a = p.lerp(80, 62, 58)*p.wd(.75, 1, 1.1) + t
    g = G(p, w + t + (n-1)*a, .62, .72)
    for i in range(n):
        x = i*a; g.poly([(x, y), (x + w, y - h), (x + w + l_, y - h), (x + t, yi), (x + w + u, y + h), (x + w, y + h)], '111011')
    return g.flipx() if right else g


GL['guilsinglleft'] = lambda p: guil(p, 1, 0); GL['guilsinglright'] = lambda p: guil(p, 1, 1)
GL['guillemotleft'] = lambda p: guil(p, 2, 0); GL['guillemotright'] = lambda p: guil(p, 2, 1)


def bar(w0, y=None, sb=.8, h=1.0):
    def f(p):
        W = w0*p.wd(.70, 1, 1.22) if not p.mono else min(w0, 600 if sb == 0 else 440); H = p.H*1.02*h; Y = (p.xh*.50 if y is None else y)
        g = G(p, W, sb, sb); g.rect(0, Y - H/2, W, Y + H/2); return g
    return f


for nm_, w_, s_ in (('hyphen', 292, .72), ('endash', 500, .55), ('emdash', 860, .55)): GL[nm_] = (lambda w_, s_: lambda p: bar(w_, MY if p.mono else None, s_)(p))(w_, s_)
GL['underscore'] = bar(560, -96, 0)


def slash(p, back=False):
    W = 330*p.wd(.72, 1, 1.2) + p.V*.4; g = G(p, W, .22, .22); w = hws(p, p.V*.94, (p.V - W) if back else W - p.V, 860); y0, y1 = -84, ASC + 34
    g.poly([(0, y0), (w, y0), (W, y1), (W - w, y1)]); return g.flipx() if back else g


GL['slash'] = lambda p: slash(p); GL['backslash'] = lambda p: slash(p, True)
B0, B1 = -132, ASC + 26


@glyph('bar')
def vbar(p): V = p.V*.92; g = G(p, V, 1.25, 1.25); g.rect(0, B0 - 20, V, B1 + 20); return g


@glyph('brokenbar')
def bbar(p): V = p.V*.92; g = G(p, V, 1.25, 1.25); m = (B0 + B1)/2; g.rect(0, B0 - 20, V, m - 56); g.rect(0, m + 56, V, B1 + 20); return g


def paren(p, flip=False):
    W = p.w(212, 1); V = p.V; g = G(p, W, .84, .30); m = (B0 + B1)/2; V1 = V*p.lerp(1, .86, .72)
    if p.mono: W = g.W = 236 + p.lerp(0, 0, 30)
    c = g.M(W - V1, B1).C(W - V1 - (W - V1)*.60, B1 - 128, 0, m + 212, 0, m).C(0, m - 212, W - V1 - (W - V1)*.60, B0 + 128, W - V1, B0, 1)
    c.L(W, B0); d = W - V; c.C(W - d*.56, B0 + 142, V, m - 208, V, m).C(V, m + 208, W - d*.56, B1 - 142, W, B1, 1)
    return g.flipx() if flip else g


GL['parenleft'] = lambda p: paren(p); GL['parenright'] = lambda p: paren(p, True)


def bracket(p, flip=False):
    V = p.V*.95; H = p.H*.96; W = V + 118*p.wd(.72, 1, 1.25); g = G(p, W, 1.05, .42)
    g.rect(0, B0, V, B1, '1001'); g.rect(V*.5, B0, W, B0 + H, '0110'); g.rect(V*.5, B1 - H, W, B1, '0110'); return g.flipx() if flip else g


GL['bracketleft'] = lambda p: bracket(p); GL['bracketright'] = lambda p: bracket(p, True)


def brace(p, flip=False):
    V = p.V*.95; H = p.H*.96; a = 78*p.wd(.72, 1, 1.25) + V*.25; W = 2*a + V; g = G(p, W, .52, .42); m = (B0 + B1)/2; r = 104; x = a
    k = p.wd(.72, 1, 1.25); ro = p.lerp(70*k, V + 28*k, V*.90); ri = p.lerp(ro - V, 28*k, V*.30); rv = H + ri*1.15; r = p.lerp(104, 112, 150); m1 = max(40, H*.5 + 8); m2 = max(92, H*.5 + 54); px = x + V - p.lerp(46, 48, 70); e_ = p.lerp(6, 14, 14)
    c = g.M(W, B1).L(x + ro, B1, 0); c.hq(x, B1 - r, .6, .6).L(x, m + m2, 0)
    c.C(x, m + m1, x - a*.40, m + H*.5, 0, m + H*.5, 1).L(0, m - H*.5, 1).C(x - a*.40, m - H*.5, x, m - m1, x, m - m2)
    c.L(x, B0 + r, 0).vq(x + ro, B0, .6, .6).L(W, B0).L(W, B0 + H).L(x + V + ri, B0 + H, 0).hq(x + V, B0 + rv, .6, .6)
    c.L(x + V, m - 88, 0).C(x + V, m - 42, x + V*.80, m - e_, px, m, 0).C(x + V*.80, m + e_, x + V, m + 42, x + V, m + 88)
    c.L(x + V, B1 - rv, 0).vq(x + V + ri, B1 - H, .6, .6).L(W, B1 - H); return g.flipx() if flip else g


GL['braceleft'] = lambda p: brace(p); GL['braceright'] = lambda p: brace(p, True)

# ---------------------------------------------------------------- mathematics (one shared width)
MY = CH*.47


def mw(p): return (500*p.wd(.72, 1, 1.2) + p.lerp(0, 0, 40)) if not p.mono else 470
def mh(p): return p.H*1.0


def lean(p, dx, dy):
    """how much the slant stretches a stroke running along (dx, dy)"""
    return math.hypot(dx + p.sk*dy, dy)/math.hypot(dx, dy)


def rot_rect(g, cx, cy, L, t, ang, r='1111'):
    c_, s_ = math.cos(ang), math.sin(ang); f = lambda x, y: (cx + x*c_ - y*s_, cy + x*s_ + y*c_)
    g.poly([f(-L/2, -t/2), f(L/2, -t/2), f(L/2, t/2), f(-L/2, t/2)], r)


@glyph('plus')
def plus(p):
    W = mw(p); t = mh(p); g = G(p, W, .7, .7); h = min(W, 500 + p.lerp(0, 0, 40)); g.rect(0, MY - t/2, W, MY + t/2); g.rect(W/2 - t*.53, MY - h/2, W/2 + t*.53, MY + h/2); return g


@glyph('minus')
def minus(p): W = mw(p); t = mh(p); g = G(p, W, .7, .7); g.rect(0, MY - t/2, W, MY + t/2); return g


@glyph('equal')
def equal(p): W = mw(p); t = mh(p)*p.lerp(1, 1, .92); g = G(p, W, .7, .7); a = p.lerp(86, 92, 118); [g.rect(0, y - t/2, W, y + t/2) for y in (MY - a, MY + a)]; return g


@glyph('notequal')
def neq(p): g = equal(p); W = g.W; w = p.V*.85; g.poly([(W*.24 - w/2, MY - 250), (W*.24 + w/2, MY - 250), (W*.76 + w/2, MY + 250), (W*.76 - w/2, MY + 250)]); return g


@glyph('plusminus')
def pm(p):
    W = mw(p); t = mh(p)*p.lerp(1, 1, .90); g = G(p, W, .7, .7); m = MY + 56; h = 420; g.rect(0, m - t/2, W, m + t/2); g.rect(W/2 - t*.53, m - h/2, W/2 + t*.53, m + h/2); g.rect(0, 0, W, t); return g


@glyph('multiply')
def times(p):
    W = mw(p)*.86; g = G(p, W, .8, .8); s_ = (p.V + p.H)/2*.95; L = math.hypot(1, 1)*(min(W, 440)) - s_*.4
    for a in (45, -45): k = lean(p, 1, a/45); rot_rect(g, W/2, MY, L/k, s_*k, math.radians(a))
    return g


@glyph('divide')
def divide(p): W = mw(p); t = mh(p); d = dotd(p)*.94; g = G(p, W, .7, .7); g.rect(0, MY - t/2, W, MY + t/2); a = t/2 + d/2 + p.lerp(100, 78, 44); g.dot(W/2, MY + a, d); g.dot(W/2, MY - a, d); return g


def chev(p, flip=False, eq=False):
    W = mw(p); t = mh(p)*p.lerp(1.03, 1.0, .92); g = G(p, W, .7, .7); m = MY + (p.lerp(60, 60, 84) if eq else 0); h = 218 - (p.lerp(18, 18, 40) if eq else 0); v = t*1.10
    s_ = -1 if flip else 1; u, l_ = v*lean(p, s_*W, h), v*lean(p, -s_*W, h)
    g.poly([(0, m + u*.52), (0, m - l_*.52), (W, m - h - l_*.5), (W, m - h + l_*.5), ((u + l_)*.25*W/h, m + (l_ - u)*.25), (W, m + h - u*.5), (W, m + h + u*.5)], '1111011')
    if eq: g.rect(0, 0, W, t)
    return g.flipx() if flip else g


GL['less'] = lambda p: chev(p); GL['greater'] = lambda p: chev(p, True)
GL['lessequal'] = lambda p: chev(p, False, True); GL['greaterequal'] = lambda p: chev(p, True, True)


def tilde_at(g, x, y, W, a, V, H):
    """wave with slanted ends"""
    g.stroke((x, y - a*.55), [('C', (x + W*.08, y + a*.45), (x + W*.17, y + a), (x + W*.28, y + a)), ('C', (x + W*.44, y + a), (x + W*.56, y - a), (x + W*.72, y - a)),
             ('C', (x + W*.83, y - a), (x + W*.92, y - a*.45), (x + W, y + a*.55))], V, H)


@glyph('asciitilde')
def atilde(p): W = mw(p); g = G(p, W, .7, .7); i = p.lerp(9, 30, 42); tilde_at(g, i, MY, W - 2*i, p.lerp(66, 58, 50), p.V*p.lerp(.94, .92, .74), p.H*p.lerp(1.05, 1.05, 1.0)); return g


@glyph('approxequal')
def approx(p): W = mw(p); g = G(p, W, .7, .7); a = p.lerp(92, 98, 122); i = p.lerp(7, 24, 32); [tilde_at(g, i, MY + s_*a, W - 2*i, p.lerp(48, 42, 34), p.V*p.lerp(.88, .86, .70), p.H*p.lerp(.94, .94, .88)) for s_ in (-1, 1)]; return g


@glyph('logicalnot')
def lnot(p): W = mw(p); t = mh(p); g = G(p, W, .7, .7); g.rect(0, MY + 70 - t, W, MY + 70); g.rect(W - t*1.06, MY - 140, W, MY + 70); return g


@glyph('asciicircum')
def acirc(p): W = mw(p)*.86; g = G(p, W, .7, .7); vee(g, 0, W, 320, p.V*p.lerp(.90, .86, .62), 1.0, up=-1); g.flipy(320); g.shift(0, CH - 320); return g


@glyph('infinity')
def infinity(p):
    W = 720*p.wd(.72, 1, 1.2) if not p.mono else 550; g = G(p, W, .6, .6); V, H = p.V*p.lerp(.92, .90, .68), p.H*p.lerp(.95, .95, .80); r = 150 if not p.mono else 128; m = W/2; x0, x1 = V/2, W - V/2
    for f_ in (lambda x: x, lambda x: W - x):
        g.stroke((f_(m), MY), [('C', (f_(m - (m - x0)*.20), MY + r*.55), (f_(x0 + (m - x0)*.72), MY + r), (f_(x0 + (m - x0)*.42), MY + r)), ('C', (f_(x0 + (m - x0)*.16), MY + r), (f_(x0), MY + r*.55), (f_(x0), MY)),
                 ('C', (f_(x0), MY - r*.55), (f_(x0 + (m - x0)*.16), MY - r), (f_(x0 + (m - x0)*.42), MY - r)), ('C', (f_(x0 + (m - x0)*.72), MY - r), (f_(m - (m - x0)*.20), MY - r*.55), (f_(m), MY))], V, H, (0, 0))
    return g


# ---------------------------------------------------------------- signs
@glyph('degree')
def degree(p): d = p.lerp(232, 250, 316)*p.wd(.80, 1, 1.12); g = G(p, d, .7, .7); t = p.H*p.lerp(1, .88, .70); g.ring(0, CH + p.ov - d, d, CH + p.ov, t*1.03, t, kh=.5523, kv=.5523); return g


@glyph('asterisk')
def asterisk(p):
    R_ = p.lerp(172, 176, 196)*p.wd(.80, 1, 1.12); W = 2*R_*math.cos(math.radians(18)); g = G(p, W, .7, .7); cy = CH - R_ + 14; t = p.V*p.lerp(1, .86, .62)
    for k_ in range(5):
        a = math.radians(90 + 72*k_); f = lambda u, v: (W/2 + u*math.cos(a) - v*math.sin(a), cy + u*math.sin(a) + v*math.cos(a))
        g.poly([f(-t*.34, -t*.40), f(R_, -t/2), f(R_, t/2), f(-t*.34, t*.40)], '0110')
    return g


@glyph('numbersign')
def hashs(p):
    W = fig(p, 610, 2.4) if not p.mono else 536; g = G(p, W, .40, .40); V = min(p.V*p.lerp(1, .88, .72), W*.185); H = min(p.H*p.lerp(1, .88, .72), 112); s_ = 62
    for x in (W*.32, W*.68): g.poly([(x - V/2 - s_, 0), (x + V/2 - s_, 0), (x + V/2 + s_, CH), (x - V/2 + s_, CH)])
    for y in (CH*.315, CH*.685): k_ = (y - CH/2)*.12; g.rect(W*.035 + k_, y - H/2, W*.965 + k_, y + H/2)
    return g


@glyph('percent')
def percent(p, n=2):
    s_ = .56; W = (p.w(820, 3.6) if not p.mono else 566) if n == 2 else 0; g = G(p, W, .5, .5); V = min(p.V*p.lerp(1, .82, .62 if p.mono else .78), W*(p.lerp(.115, .115, .165) if p.mono else .150)); H = min(p.H*p.lerp(1, .84, .68 if p.mono else .80), 92 if p.mono else 108)
    w_ = W*.425; h = CH*.52 if not p.mono else CH*.46
    g.ring(0, CH + p.ov - h, w_, CH + p.ov, V, H); g.ring(W - w_, -p.ov, W, h - p.ov, V, H); a = W*.27; g.poly([(a - V*.4, 0), (a + V*.62, 0), (W - a + V*.4, CH), (W - a - V*.62, CH)]); return g


@glyph('perthousand')
def permille(p):
    g = percent(p); W = g.W; w_ = W*.425; V = min(p.V*p.lerp(1, .82, .62 if p.mono else .78), W*(.115 if p.mono else .150)); H = min(p.H*p.lerp(1, .84, .68 if p.mono else .80), 92 if p.mono else 108); h = CH*.52; a = p.SB*.75
    if p.mono: g.scale(.70, 1); W = g.W; w_ = W*.425; h = CH*.46; a = 14; V *= .70
    g.ring(W + a, -p.ov, W + a + w_, h - p.ov, V, H); g.W = W + a + w_; return g


@glyph('ampersand')
def amp(p):
    W = p.w(636, 2.4, True) if not p.mono else 540; g = G(p, W, .46, .16); V, H = p.VC*p.lerp(1, .97, .84), p.HC*p.lerp(1, .97, .90); v, h = V/2, H/2
    bw = W*.86; xw = W*.375; T_ = CH + p.ov - h; rx = max(W*.205, V*.90); B = -p.ov + h; yu = CH*.765
    # long diagonal, upper loop, lower bowl, arm
    x1, y1 = W - V*.72, h*.0
    xl = xw - rx
    jx, jy = xl + (xw - xl)*.46, CH*.545; k = (jx - x1)/jy; nx, ny = xw + rx*.02, CH*.545
    c = g.stroke((x1, 0), [('L', (jx, jy)), ('C', (jx + CH*.056*k, CH*.601), (xl, CH*.685), (xl, yu)), ('C', (xl, yu + (T_ - yu)*.60), (xw - rx*.55, T_), (xw, T_)),
             ('C', (xw + rx*.55, T_), (xw + rx, yu + (T_ - yu)*.60), (xw + rx, yu)), ('C', (xw + rx, CH*.655), (xw + rx*.62, CH*.60), (nx, ny)),
             ('C', (nx - rx*.60*1.60, ny - CH*.055*1.60), (v, CH*.36), (v, CH*.235)), ('C', (v, CH*.235 - (CH*.235 - B)*.60), (W*.39 - (W*.39 - v)*.60, B), (W*.39, B)), ('C', (W*.60, B), (bw - v, CH*.17), (bw - v, CH*.415))], V, H)
    # the leg ends flat on the baseline like K and R
    x, y, r = c.start; c.start = (x - y*k, 0, r); L_, (x, y), r = c.seg[-1]; c.seg[-1] = (L_, (x - y*k, 0), r)
    return g


@glyph('at')
def at(p):
    W = p.w(880, 3, True) if not p.mono else 562; g = G(p, W, .55, .55); V = p.V*p.lerp(1, .80, p.wd(.54, .62, .64)); H = p.H*p.lerp(1, .82, p.wd(.62, .68, .70))
    if p.mono: V = p.V*p.lerp(1, .70, .62); H = p.H*p.lerp(1, .76, .66); V = p.V*p.lerp(1, .70, .52)
    T_, B = CH + 10, -138; m = (T_ + B)/2; v, h = V/2, H/2; xr = W*.715; iw = W*.42; x0 = xr - iw; ih = 222 if not p.mono else 200
    g.oval(x0 - v, m - ih - h, xr, m + ih + h); g.oval(x0 + v, m - ih + h, xr - V, m + ih - h, True)
    # inner stem hooks into the outer ring
    g.stroke((xr - v, m + ih - (p.lerp(0, 14, 10) if p.mono else 0)), [('L', (xr - v, m - ih*.52)), ('C', (xr - v, m - ih*.88), (xr + W*.03, m - ih - 2), (xr + W*.09, m - ih - 2)), ('C', (W - v - W*.045, m - ih - 2), (W - v, m - ih*(.62 if p.mono else .40)), (W - v, m + 26)),
             ('C', (W - v, m + 26 + (T_ - h - m - 26)*.575), (W*.51 + (W*.49 - v)*.575, T_ - h), (W*.51, T_ - h)), ('C', (W*.22, T_ - h), (v, m + (T_ - m)*.58), (v, m)), ('C', (v, m - (m - B)*.58), (W*.22, B + h), (W*.52, B + h)), ('C', (W*.62, B + h), (W*.70, B + h + 12), (W*.775, B + h + 42))], V, H)
    c = g.cons[-1]; X = W*.785; j = 6; k = 30/(W*.075)
    for i in (j, j + 1): sg = c.seg[i]; x, y = sg[-2]; c.seg[i] = sg[:-2] + ((X, y + (X - x)*k), sg[-1])
    return g


@glyph('section')
def section(p):
    W = p.w(430, 2); V = p.V*p.lerp(1, .88, p.wd(.78, .66, .66)); H = V*.92; g = G(p, W, .6, .6); T_, B = CH + p.ov, -128; v, h = V/2, H/2; m = (T_ + B)/2
    a, b = split(((v + W*.05, T_ - 158), (v + W*.05, T_ - 292), (W - v, m + 92), (W - v, m - 62)), .5)
    for f_ in (lambda x, y: (x, y), lambda x, y: (W - x, 2*m - y)):
        q = lambda *z: tuple(f_(*k) for k in z)
        g.stroke(f_(W - v - W*.045, T_ - 170), [('C',) + q((W - v - W*.045, T_ - 170 + (170 - h)*.57), (W*.50 + (W*.455 - v)*.56, T_ - h), (W*.50, T_ - h)), ('C',) + q((W*.50 - (W*.45 - v)*.57, T_ - h), (v + W*.05, T_ - 158 + (158 - h)*.57), (v + W*.05, T_ - 158)),
                 ('C',) + q(*a[1:]), ('C',) + q(*b[1:]), ('C',) + q((W - v, m - 110), (W*.84, m - 140), (W*p.lerp(.70, .675, .68), m - p.lerp(157, 160, 163)))], V, H, (2, 0))
    return g


@glyph('paragraph')
def para(p):
    W = p.w(520, 2.6); V = p.V*p.lerp(1, .84, .62); g = G(p, W, .4, .9); y0 = CH*.42; xs = W*.42; xa = W - V*2 - W*.17
    c = g.M(xa + V, CH, 0).L(xs, CH, 0).hq(0, (CH + y0)/2, p.kh, p.kv).vq(xs, y0, p.kh, p.kv).L(xa + V, y0, 0)
    g.rect(xa, -100, xa + V, CH, '1100'); g.rect(W - V, -100, W, CH, '1110'); g.rect(xa + V*.5, CH - p.H*.9, W - V*.9, CH, '0000'); return g


def circled(p, ch, s_=.52, d=None):
    d = d or 760*p.wd(.80, 1, 1.15); d = d if not p.mono else 560; g = G(p, d, .55, .55); t = p.H*p.lerp(1, .74, .46); m = CH/2; hh = min(d, 760)/2
    g.ring(0, m - hh, d, m + hh, t*1.02, t, kh=.5523 if p.wdth == 100 else None, kv=.5523 if p.wdth == 100 else None)
    q = p.small(s_); q.V, q.H, q.VC, q.HC = [z*p.lerp(1, .97, .98) for z in (q.V, q.H, q.VC, q.HC)]
    k_ = GL[ch](q); f = s_ if not p.mono else s_*.72
    g.add(k_.scale(f, s_ if not p.mono else s_*.80), (d - k_.W)/2 + 0, m - CH*(s_ if not p.mono else s_*.80)/2); return g


GL['copyright'] = lambda p: circled(p, 'C', .54); GL['registered'] = lambda p: circled(p, 'R', .50)


@glyph('trademark')
def tm(p):
    q = p.small(.46); qt = p.small(.46)
    if p.mono: qt.VC = min(q.VC, q.dense(520, 3.4, True, .80)*1.16); qt.HC = min(q.HC, qt.VC*.88)
    a, b_ = GL['T'](qt).scale(.46), GL['M'](q).scale(.46); s_ = p.lerp(44, 34, 20); g = G(p, a.W + b_.W + s_, .5, .6); g.add(a, 0, CH*.54); g.add(b_, a.W + s_, CH*.54)
    if p.mono: g.scale(min(1, 540/g.W), 1)
    return g


@glyph('Euro')
def euro(p):
    W = fig(p, 580, 1.8)*.975; g = G(p, W, .40, .44); V, H = p.VC, p.HC; T_, B = CH + p.ov, -p.ov; f = capterm(p)*.90; xo = W*.13; cx = xo + (W - xo)*.54
    open_round(g, W, W, V, H, T_, B, cx, cx + W*p.lerp(0, .004, .01), T_ - CH*f, B + CH*f, xo); h = H*p.lerp(1, .82, .60); a = p.lerp(52, 62, 72)
    for y, x1 in ((CH/2 + a, W*.80), (CH/2 - a, W*.76)): g.rect(0, y - h/2, x1, y + h/2)
    return g


@glyph('dollar')
def dollar(p):
    q = fig(p, 540); g = G(p, q, .5, .5); f = capterm(p) - .012; V = p.VC*p.lerp(1, .97, .92); W = q
    ess(g, W, CH, V, p.HC*p.lerp(1, .97, .90), W*.03, W, CH + p.ov - CH*f, -p.ov + CH*f, W*.965, 0, p.VC*p.lerp(1, .95, .80), math.radians(p.wd(28, 20, 15) + p.lerp(3, 0, -1)))
    v = p.V*p.lerp(1, .86, .66); g.rect(W/2 - v/2, CH - p.HC*.5, W/2 + v/2, CH + 98, '0011'); g.rect(W/2 - v/2, -98, W/2 + v/2, p.HC*.5, '1100'); return g


@glyph('cent')
def cent(p): g = GL['c'](p); v = p.V*p.lerp(1, .86, .68); x = g.W*.52; g.rect(x - v/2, p.xh - p.H*.5, x + v/2, p.xh + 98, '0011'); g.rect(x - v/2, -98, x + v/2, p.H*.5, '1100'); g.l = g.r = .5; return g


@glyph('sterling')
def sterling(p):
    W = fig(p, 530, 1.7); g = G(p, W, .4, .4); V, H = p.VC, p.HC; T_ = CH + p.ov; xs = W*.17; R_ = W*p.lerp(.94, .95, 1); cx = xs + (R_ - xs)*p.lerp(.54, .53, .49); ys = CH*.66; yt = CH*p.lerp(.735, .735, .70)
    xq = p.lerp(xs*.72, xs + V*.35, xs + V*.62); a, b = arc(cx, cx + W*.01, T_, H, V, R_, yt, yt - CH*.10, .56, .56)
    c = g.M(*a[3]); bk(c, a); c.hq(xs, ys, p.kh, p.kv).L(xs, CH*.32, 0).C(xs, CH*.32 - (CH*.32 - H)*.55, xs*.62, H, 0, H, 1).L(0, 0).L(W, 0).L(W, H).L(xq, H, 0)
    c.C(xq + (xs + V - xq)*.62, H + (CH*.36 - H)*.22, xs + V, H + (CH*.36 - H)*.55, xs + V, CH*.36).L(xs + V, ys, 0).vq(cx + W*.01, T_ - H, p.kh, p.kv); fw(c, b, 2)
    g.rect(0, CH*.36, W*.74, CH*.36 + H*.94); return g


@glyph('yen')
def yen(p):
    g = GL['Y'](p); W = g.W; h = p.HC*p.lerp(1, .80, .60); [g.rect(W*.10, y - h/2, W*.90, y + h/2) for y in (CH*.375, CH*.375 - h - p.lerp(76, 62, 40))]; return g


@glyph('currency')
def currency(p):
    W = 520*p.wd(.74, 1, 1.2) if not p.mono else 500; g = G(p, W, .6, .6); r = W*.36; m = CH*.48; t = p.V*p.lerp(1, .85, .66)
    g.ring(W/2 - r, m - 188, W/2 + r, m + 188, t, p.H*p.lerp(1, .88, .72))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = W/2 + sx*r*.66, m + sy*188*.66; e_ = 118; a = math.atan2(sy, sx); rot_rect(g, x + math.cos(a)*e_*.5*p.wd(.8, 1, 1), y + math.sin(a)*e_*.5, e_, t, a, '0110')
    return g


@glyph('dagger')
def dagger(p): W = p.w(380, 1.4); g = G(p, W, .6, .6); V, H = p.V, p.H; g.rect(W/2 - V/2, -110, W/2 + V/2, CH); g.rect(0, p.xh - H - 6, W, p.xh - 6); return g


@glyph('daggerdbl')
def ddagger(p): g = dagger(p); g.rect(0, 74, g.W, 74 + p.H); return g


# ---------------------------------------------------------------- arrows
def arrow(p, ang=0, both=False):
    n = 620 if not p.mono else 540; W = n*(p.wd(.80, 1, 1.15) if not p.mono else 1); m = MY; t = p.H*1.0; h = p.lerp(170, 176, 214)*(p.wd(.85, 1, 1) if both else 1)
    if both and p.mono: h = p.lerp(170, 165, 168); t *= p.lerp(1, 1, .84)
    elif both: W += p.lerp(0, 40, 130)
    g = G(p, W, .7, .7); s2 = math.sqrt(.5); L = h*math.sqrt(2)
    a_ = math.radians(ang); ts = t*lean(p, math.cos(a_), math.sin(a_)); w_ = lambda dx, dy: t*s2*lean(p, dx*math.cos(a_) - dy*math.sin(a_), dx*math.sin(a_) + dy*math.cos(a_))
    def head(d):
        x = W if d > 0 else 0
        # chevron with a mitred tip
        u, l_ = w_(-d, 1), w_(-d, -1); pts = [(x, m), (x - d*h, m + h), (x - d*(h + u), m + h - u), (x - d*(u + l_), m + l_ - u), (x - d*(h + l_), m - h + l_), (x - d*h, m - h)]
        g.poly(pts, '111011')
    head(1); (head(-1) if both else None); g.rect(t*.7 if both else 0, m - ts/2, W - t*.75, m + ts/2, '0000' if both else '1001')
    if ang:
        a = math.radians(ang); cx = W/2; f = lambda x, y: (cx + (x - cx)*math.cos(a) - (y - m)*math.sin(a), m + (x - cx)*math.sin(a) + (y - m)*math.cos(a))
        g.cons = [c_map(c, f) for c in g.cons]
        if ang % 180 == 90: w_ = 2*h + t*.5; g.shift(w_/2 - cx); g.W = w_
        elif ang % 90:
            e = W/2*s2; k = t/2*s2; right = math.cos(a) > 0; up = math.sin(a) > 0
            g.shift(-(cx - e - (k if right else 0)), k*(.5 if up else -.5)*1); g.W = 2*e + k
    return g


for nm, a in dict(arrowright=0, arrowup=90, arrowleft=180, arrowdown=270, uni2197=45, uni2196=135, uni2199=225, uni2198=315).items():
    GL[nm] = (lambda a: lambda p: arrow(p, a))(a)
GL['arrowboth'] = lambda p: arrow(p, 0, True); GL['arrowupdn'] = lambda p: arrow(p, 90, True)


@glyph('checkmark')
def check(p):
    W = 560*p.wd(.8, 1, 1.12) if not p.mono else 500; g = G(p, W, .6, .6); v = p.H*1.04; xk = W*.36; y0 = CH*.10; y1 = CH*.86; yl = CH*.44
    g.stroke((v*.6, yl), [('L', (xk, y0 + v)), ('L', (W - v*.6, y1))], v, v, jr=(1,)); return g


@glyph('command')
def command(p):
    W = 640*p.wd(.86, 1, 1.08) if not p.mono else 560; g = G(p, W, .6, .6); t = p.H*p.lerp(1, .80, .54); r = W*.31; m = CH/2; k = .5523; cc = W/2 - r/2
    for sx in (1, -1):
        for sy in (1, -1):
            f = lambda x, y: (W/2 + sx*x, m + sy*y)
            for o, ho in ((0, False), (t, True)):      # each loop: square towards the centre, round elsewhere
                R_ = r/2 - o; n = cc - R_; q = g.M(*f(n, n), 0, ho).L(*f(cc, n), 0)
                q.C(*f(cc + R_*k, n), *f(cc + R_, cc - R_*k), *f(cc + R_, cc)).C(*f(cc + R_, cc + R_*k), *f(cc + R_*k, cc + R_), *f(cc, cc + R_)).C(*f(cc - R_*k, cc + R_), *f(n, cc + R_*k), *f(n, cc))
    a = W/2 - r
    for s_ in (1, -1):
        x0, x1 = sorted((s_*a, s_*(a + t))); g.rect(W/2 + x0, m - a - t/2, W/2 + x1, m + a + t/2, '0000'); g.rect(W/2 - a - t/2, m + x0, W/2 + a + t/2, m + x1, '0000')
    return g


# ---------------------------------------------------------------- small figures and fractions
def smallfig(n, dy, s_=.60):
    def f(p):
        q = p.small(s_); g = GL[FIG[n]](q); g.scale(s_*(1 if not p.mono else .98), s_); g.p = p; g.l = g.l*.62 + .04; g.r = g.r*.62 + .04; return g.shift(0, dy)
    return f


for i_ in range(10):
    GL[FIG[i_] + '.sups'] = smallfig(i_, CH*.44); GL[FIG[i_] + '.subs'] = smallfig(i_, -CH*.16)
    GL[FIG[i_] + '.numr'] = smallfig(i_, CH*.40); GL[FIG[i_] + '.dnom'] = smallfig(i_, 0)


@glyph('fraction')
def fraction(p):
    W = 330*p.wd(.72, 1, 1.18); k = p.lerp(-1.5, -1.45, -1.9) if not p.mono else -.95; g = G(p, W, k, k - (p.lerp(.35, .35, .8) if not p.mono else 0)); w = p.V*p.lerp(1, .84, .62); g.poly([(0, 0), (w, 0), (W, CH), (W - w, CH)]); return g


def frac(a, b):
    def f(p):
        n, d_, s_ = GL[FIG[a] + '.numr'](p), GL[FIG[b] + '.dnom'](p), fraction(p); w = p.V*p.lerp(1, .84, .62); g = G(p, 0, .5, .5); k = p.wd(.75, 1, 1.12)
        o_ = p.lerp(46, 42, 34)*k; tn = {3: .4, 5: .4, 7: 1.4}.get(a, 0)*p.lerp(80, 64, 50)*k; td = (p.lerp(56, 34, 22)*k if b == 4 else 0)
        xs = n.W + o_ - tn - (s_.W - w)*.40; xd = xs + s_.W*.76 - p.lerp(44, 28, 18)*k - td
        g.add(n); g.add(s_, xs); g.add(d_, xd); g.W = xd + d_.W
        if p.mono: g.scale(548/g.W, 1)
        return g
    return f


for nm, ab in dict(onehalf=(1, 2), onequarter=(1, 4), threequarters=(3, 4), onethird=(1, 3), twothirds=(2, 3), oneeighth=(1, 8), threeeighths=(3, 8), fiveeighths=(5, 8), seveneighths=(7, 8)).items(): GL[nm] = frac(*ab)


def ordinal(ch):
    def f(p): s_ = .62; q = p.small(s_); g = GL[ch](q).scale(s_); g.p = p; g.l = g.r = .5; return g.shift(0, CH - p.xh*s_ - 4)
    return f


GL['ordfeminine'] = ordinal('a'); GL['ordmasculine'] = ordinal('o')


@glyph('zero.zero')
def slashed(p):
    g = GL['zero'](p); W = g.W; v = p.V*p.lerp(1, .70, .46); a, b_ = p.VC*.62 + (W - 2*p.VC)*.075, CH*.20
    g.stroke((a, b_), [('L', (W - a, CH - b_))], v, v, (0, 0)); return g


# ---------------------------------------------------------------- special letters
def eszett0(p):
    W = max(p.w(500), p.V*3.45); V, H = p.V, p.H; g = G(p, W, 1, .52); T = ASC + p.ov; B = -p.ov; Hm = H*p.lerp(1, .94, .82); cx = W*.475; ym = CH*.535; Ru = W*.93; xj = W*.50; xl = W*.41
    c = g.M(0, 0).L(0, T - 200, 0).vq(cx, T, p.kh, p.kv).hq(Ru, (T + ym)/2 + 4, p.kh, p.kv).vq(xj, ym - Hm/2, p.kh, p.kv).L(xl, ym - Hm/2, 1).L(xl, ym + Hm/2, 1)
    c.L(xj - 6, ym + Hm/2, 0).hq(Ru - V, (T - H + ym + Hm/2)/2, p.kh, p.kv).vq(cx, T - H, p.kh, p.kv).hq(V, T - 206, p.kh, p.kv).L(V, 0)
    y1 = ym + Hm/2; mo = (y1 + B)/2 - 4; xb = max(W*.355, V + p.lerp(40, 34, 26))
    c = g.M(xb, B + 10, 2).C(xb + 24, B + 3, W*.44, B, W*.48, B).hq(W, mo, p.kh, p.kv).vq(xj, y1, p.kh, p.kv).L(xl, y1, 1).L(xl, y1 - Hm, 1).L(xj - 4, y1 - Hm, 0)
    c.hq(W - V, (y1 - Hm + B + H)/2, p.kh, p.kv).vq(W*.475, B + H, p.kh, p.kv).C(W*.44, B + H, xb + 22, B + H + 3, xb, B + H + 9, 2); return g


def Eszett0(p):
    W = cap(p, 590); V, H = p.VC, p.HC; g = G(p, W, 1, .52); T = CH; B = -p.ov; xk = W*.36; Hm = H*.95; yk = CH*.60
    xr = W*.935; w = hwid(V*.86, W*.34, CH - yk); ys = CH - H
    c = g.M(0, 0).L(0, T - 232, 0).vq(W*.42, T, p.kh, p.kv).L(xr, T).L(xr, T - H*.98)
    c.L(W*.42 + V*p.lerp(1.2, .95, .85), yk - Hm*.0, 0).L(W*.42 - V*.10, yk, 0).L(xr - w*1.04, ys, 0).L(W*.43, ys, 0).hq(V, T - 238, p.kh, p.kv).L(V, 0)
    y1 = yk + Hm*.16; xj = W*.52; mo = (y1 + B)/2; yb = CH*.10; x0 = max(W*.315, V + p.lerp(40, 34, 26))
    c = g.M(W*.42 - V*.10, yk, 0).L(W*.42 + min(V*.55, W*.09), y1, 0).L(xj, y1, 0).hq(W, mo, p.kh, p.kv).vq(W*.515, B, p.kh, p.kv).C(W*.43, B, W*.37, B + 10, x0, B + 34, 2).L(x0, B + 34 + H*1.06, 1)
    c.C(W*.39, B + H + 10, W*.44, B + H, W*.505, B + H).hq(W - V, (y1 - Hm + B + H)/2, p.kh, p.kv).vq(xj, y1 - Hm, p.kh, p.kv).L(W*.42 - V*.10, y1 - Hm, 1); return g


@glyph('germandbls')
def eszett(p):
    g=eszett0(p);W,V,H=g.W,p.V,p.H;B=-p.ov;xb=max(W*.355,V+p.lerp(40,34,p.wd(42,58,58)));a1,a2,k=W*.48,W*.475,1
    c=g.cons[1]
    if p.rounded:       # the round cap sits at 36 % of this curve: aim it at xb, keep the end almost level
        xc=xb+H*.46;a1=a2=max(a1,xc+16);xb=a1-(a1-xc)/.361;k=.3;q=c.seg[-2];c.seg[-2]=q[:3]+((a2,B+H),0)
    e=a1-xb;c.start=(xb,B+10*k,2);c.seg[0]=('C',(xb+e*.30,B+3*k),(xb+e*.66,B),(a1,B),0)
    e=a2-xb;c.seg[-1]=('C',(a2-e*.34,B+H),(xb+e*.30,B+H+3*k),(xb,B+H+9*k),2);return g


@glyph('uni1E9E')
def Eszett(p):
    g=Eszett0(p);W,V,H=g.W,p.VC,p.HC;B=-p.ov;xr=W*.935;ys=CH-H;yk=CH*.60;x0_=W*.42-V*.10;w=V
    for _ in range(12):w=min(hws(p,V*.93,xr-w-x0_,ys-yk),W*.42)
    c=g.cons[0];q=c.seg
    q[4]=('L',(x0_+w,yk),0);q[3]=('L',(xr,ys),1);q[6]=('L',(xr-w,ys),0)
    x0=max(W*.315,V+p.lerp(40,34,p.wd(42,58,58)));a1,a2,k,hi=W*.515,W*.505,1,B+16+H*1.02;c=g.cons[1];q=c.seg
    if p.rounded:
        xc=x0+H*.46;a1=a2=max(a1,xc+16);x0=a1-(a1-xc)/.392;k=.2;hi=B+H+2.5;q[3]=q[3][:3]+((a1,B),0)
    e=a1-x0
    q[4]=('C',(a1-e*.40,B),(x0+e*.28,B+4*k),(x0,B+16*k),2);q[5]=('L',(x0,hi),1)
    q[6]=('C',(x0+e*.28,B+H+5*k),(a2-e*.40,B+H),(a2,B+H),0);return g


@glyph('ae')
def ae(p):
    a_ = GL['a'](p); e_ = GL['e'](p)
    if p.mono:
        a_.scale(.66, 1); e_.scale(.66, 1); v = p.V*.68; x = a_.W - v; g = G(p, x + e_.W, a_.l, e_.r); g.add(a_); g.add(e_, x); return g
    V=p.V;W=a_.W;B=-p.ov;cb=W*.40;H=p.H*p.lerp(1,.98,.92);m=p.xh/2
    j=p.xh*p.lerp(.42,.24,.19)
    c=a_.cons[0];n=Con(c.start[0],j,0);n.seg=list(c.seg);n.seg[-1]=('L',(c.seg[-1][1][0],j),0);a_.cons[0]=n
    s=a_.cons[1].seg;yi=p.xh*p.lerp(.46,.40,.36);ci=cb+W*p.lerp(0,.035,.035)
    s[3]=('C',(cb+(W-cb)*p.kh,B),(W,B+(m-B)*(1-p.kv)),(W,m),0);s[4]=('L',(W-V*.4,m),0)
    s[5]=('L',(W-V*.4,yi),0);s[6]=('L',(W-V,yi),0);s[7]=('C',(W-V,yi-(yi-B-H)*.60),(ci+(W-V-ci)*.575,B+H),(ci,B+H),0)
    x=W-V;g=G(p,x+e_.W,a_.l,e_.r);g.add(a_);g.add(e_,x);return g


@glyph('oe')
def oe(p):
    a_ = GL['o'](p); e_ = GL['e'](p)
    if p.mono: a_.scale(.62, 1); e_.scale(.62, 1)
    v = p.V*(1.03 if not p.mono else .64); x = a_.W - v*1.0; g = G(p, x + e_.W, a_.l, e_.r); g.add(a_); g.add(e_, x); return g


@glyph('AE')
def AE(p):
    e_ = GL['E'](p); W0 = cap(p, 652, 1.9) if not p.mono else 440; V, H = p.VC, p.HC
    if p.mono: e_.scale(.62, 1); V *= .72
    xe = W0*.60; g = G(p, xe + e_.W, .16, .5); g.add(e_, xe); w = V*1.2; h_ = CH; xt = xe - V*.30
    for _ in range(9): w = hws(p, V*.92, xt, h_)
    g.poly([(0, 0), (w, 0), (xe + V*.6, CH*.985), (xe + V*.6, CH), (min(xt, xe + V*.4 - w*.2), CH)], '11001'); yb = CH*p.lerp(.262, .245, .205); g.rect(yb/CH*xt + w*.5, yb, xe + V*.5, yb + H*.96, '0000'); return g


@glyph('OE')
def OE(p):
    e_ = GL['E'](p); W0 = cap(p, 706); V, H = p.VC, p.HC; T_, B = CH, 0
    if p.mono: e_.scale(.58, 1); W0 = 400; V *= .74
    xe = W0*.56; g = G(p, xe + e_.W, .58, .5); g.add(e_, xe); m = CH/2; cx = W0*.5; xm = xe + V*.5
    c = g.M(xm, CH, 0).L(cx, CH, 0).hq(0, m, p.kh, p.kv).vq(cx, 0, p.kh, p.kv).L(xm, 0, 0).L(xm, H, 0).L(cx + V*.1, H, 0).hq(V*1.03, m, p.kh, p.kv).vq(cx + V*.1, CH - H, p.kh, p.kv).L(xm, CH - H, 0); return g


def slashed_o(base, h):
    def f(p):
        g = GL[base](p); W = g.W; v = p.V*p.lerp(1, .74, .46); e_ = p.lerp(30, 26, 22); H_ = h(p); y0, y1 = -e_ - p.ov, H_ + e_ + p.ov
        a, b = W*.10 - e_*.5, W*.90 + e_*.5; w = hwid(v, b - a, y1 - y0); g.poly([(a - w/2, y0), (a + w/2, y0), (b + w/2, y1), (b - w/2, y1)]); return g
    return f


GL['oslash'] = slashed_o('o', lambda p: p.xh); GL['Oslash'] = slashed_o('O', lambda p: CH)


@glyph('eth')
def eth(p):
    W=p.w(516);V,H=p.V*1.03,p.H;g=G(p,W,.58,.58);T=p.xh*.94;y=(T-p.ov)/2;g.ring(0,-p.ov,W,T,V,H)
    y1=ASC;x0=W*p.lerp(.24,.20,.15);wt=p.V*p.lerp(p.wd(1.25,1.48,1.72),p.wd(1.20,1.42,1.60),1.12);h=y1-y
    c=g.M(W,y,0).C(W,y+h*.44,x0+wt+(W-x0-wt)*.52,y1-h*.26,x0+wt,y1,1).L(x0,y1,1).C(x0+(W-V-x0)*.52,y1-h*p.lerp(.265,.285,.30),W-V,y+h*p.lerp(.438,.43,.42),W-V,y,0)
    v=p.H*p.lerp(1,.84,.62)*1.085;f=lambda x:ASC-p.lerp(104,104,118)+(x-W*.5)*.42;a,b=W*.18,W*.82
    g.poly([(a,f(a)-v/2),(b,f(b)-v/2),(b,f(b)+v/2),(a,f(a)+v/2)]);return g


@glyph('thorn')
def thorn(p): W = p.w(490); g = G(p, W, 1, .58); stem(g, 0, p.V, DESC, ASC); bowl(g, W, p.V, p.xh, 0); return g


@glyph('Thorn')
def Thorn(p): W = cap(p, 520); g = G(p, W, 1, .46); stem(g, 0, p.VC, 0, CH); pbowl(g, W, p.VC, p.HC, CH*.185, CH*.185 + CH*p.lerp(.575, .585, .62)); return g


def crossed(base, x0, x1, y, hf=.92):
    """base letter with an extra bar; x in stems from the left edge of the main stem"""
    def f(p):
        g = GL[base](p); h = p.H*hf*p.lerp(1, .95, .76); W = g.W; a, b_, Y = x0(p, W), x1(p, W), y(p); g.rect(a, Y - h/2, b_, Y + h/2)
        if not p.mono: l_, r_ = max(0, -a - g.l*p.SB*.45), max(0, b_ - W - g.r*p.SB*.45); g.shift(l_); g.W += l_ + r_
        return g
    return f


ov = lambda p: p.lerp(66, 58, 44)*p.wd(.66, 1, 1.2)*(1 if not p.mono else .8)
GL['dcroat'] = crossed('d', lambda p, W: W - p.V - ov(p)*2.4, lambda p, W: W + ov(p)*p.lerp(1, .95, .95), lambda p: ASC - 104)
GL['hbar'] = crossed('h', lambda p, W: -ov(p)*p.lerp(1, .95, .95), lambda p, W: p.V + ov(p)*2.4, lambda p: ASC - 104)
GL['Eth'] = crossed('D', lambda p, W: -ov(p)*1.2, lambda p, W: p.VC + ov(p)*2.4, lambda p: CH*.51, 1)
GL['Hbar'] = crossed('H', lambda p, W: -ov(p)*.9, lambda p, W: W + ov(p)*.9, lambda p: CH*.765)
GL['tbar'] = crossed('t', lambda p, W: 0, lambda p, W: W*.95, lambda p: p.xh*.47)
GL['Tbar'] = crossed('T', lambda p, W: W*.5 - p.VC*.5 - ov(p)*1.7, lambda p, W: W*.5 + p.VC*.5 + ov(p)*1.7, lambda p: CH*.45)


def lslash(base):
    def f(p):
        g = GL[base](p); V = p.VC if base == 'L' else p.V; o_ = ov(p)*1.35; m = CH*(.45 if base == 'L' else .52); cx = V/2 if not (p.mono and base == 'l') else 440*.36 + V/2; t = p.H*p.lerp(1, .95, .78)
        x0, x1 = cx - V/2 - o_, cx + V/2 + o_; s_ = .42; v = t/math.cos(math.atan(s_)); f_ = lambda x: m + (x - cx)*s_
        g.poly([(x0, f_(x0) - v/2), (x1, f_(x1) - v/2), (x1, f_(x1) + v/2), (x0, f_(x0) + v/2)])
        if base == 'L' and not p.mono: l_ = max(0, -x0 - p.SB*.45); g.shift(l_); g.W += l_
        if base == 'l' and not p.mono: g.shift(o_); g.W += 2*o_; g.l = g.r = .30
        return g
    return f


GL['lslash'] = lslash('l'); GL['Lslash'] = lslash('L')


def eng_hook(g, W, V, H, D_, ex):
    p = g.p
    if p.mono: r = max(140, H + 30); xe = W - max(V + ex, r*1.02 + 24); xj = W - max(r*1.02 - 2, V + p.lerp(10, 10, 40)); ri = max(r + 6, H + p.lerp(30, 30, 44))
    else:                                               # same hook as j
        q = p.w(170, 1) + p.lerp(0, 10, 54) + V - p.V; r = max(min(150, q*.85), V + 42); xe = W - (max(q, r*1.02 + p.lerp(0, 0, p.wd(0, 22, 22)) + H*.56) if p.rounded else q)
        xj = W - r*1.02 - p.lerp(-2, -2, p.wd(-2, 22, 22)); ri = max(r + 6 - p.lerp(0, 0, p.wd(0, 24, 24)), H + 44)
    c = g.M(W, 100, 0).L(W, D_ + r, 0).vq(W - r*1.02, D_, .6, .6).L(xe, D_).L(xe, D_ + H).L(xj, D_ + H, 0).hq(W - V, D_ + ri, .6, .6).L(W - V, 100, 0)


@glyph('eng')
def eng(p):
    W = p.w(440); V, H = p.V, p.H; g = G(p, W, 1, .93); stem(g, 0, V, 0, p.xh); c = arch(g, 0, W, V, foot=60)
    c.seg = [(q[0],) + q[1:-1] + (0,) for q in c.seg]; eng_hook(g, W, V, H, DESC, 74); return g


@glyph('Eng')
def Eng(p):
    g = N(p); W = g.W; V = p.dense(W, 2.5, True, .74); w = V*1.15
    for _ in range(9): w = hws(p, V*.98, w - W, CH)
    s = CH/(W - w); k = s*V*.5; yq = -(w - V)*s
    g.cons = g.cons[:1]; stem(g, W - V, V, 60, CH, '0011'); eng_hook(g, W, V, p.HC*p.lerp(1, 1, p.wd(.84, .84, .78)), DESC, 80)
    g.poly([(W - V, yq), (W - V*.5, yq), (W - V*.5, k), (w, CH), (V*.5, CH), (V*.5, CH - k)], '000100'); return g


@glyph('minute')
def minute(p): g = qs(p); return slant(g)


@glyph('second')
def second(p): return slant(qd(p))


def slant(g):
    k = .20; y0 = CH + 14 - 256; g.cons = [c_map(c, lambda x, y: (x + (y - y0)*k, y)) for c in g.cons]; g.W += 256*k; return g


@glyph('numero')
def numero(p):
    q = p
    if p.mono: q = P.__new__(P); q.__dict__.update(p.__dict__); q.V *= p.lerp(1.30, 1.15, 1.0); q.VC *= p.lerp(1.30, 1.15, 1.0)
    n_ = GL['N'](q); o_ = GL['ordmasculine'](q); gap = p.SB*.8; g = G(p, n_.W + gap + o_.W, .97, .5); g.add(n_); g.add(o_, n_.W + gap); h = p.H*p.lerp(1, .82, .60); y = CH - p.xh*.62 - 74
    g.rect(n_.W + gap, y - h, g.W, y)
    if p.mono: g.scale(556/g.W, 1)
    return g


@glyph('kgreenlandic')
def kgreen(p): W = p.w(462, 2); g = G(p, W, 1, .14); stem(g, 0, p.V, 0, p.xh); legs(g, W, p.V, p.xh, p.V*.94, p.H); return g


@glyph('mu')
def mu(p): W = p.w(440); g = GL['u'](p); g.rect(0, DESC, p.V, p.xh*.5, '1100'); return g


@glyph('pi')
def pi_(p):
    W = p.w(540); g = G(p, W, .3, .3); V, H = p.V*.97, p.H; g.rect(0, p.xh - H, W, p.xh); [stem(g, x, V, 0, p.xh - H*.5, '1100') for x in (W*.15, W*.85 - V)]; return g


@glyph('Omega')
def Omega(p):
    W = cap(p, 700); g = G(p, W, .5, .5); V, H = p.VC*1.0, p.HC; T = CH + p.ov; x0, x1 = W*.02, W*.98; m = CH*.54; xf = W*.5 - p.lerp(66, 62, 32)*p.wd(.7, 1, 1.2); xi = min(xf, x0 + W*.17 + V*1.2)
    for f_ in (lambda x: x, lambda x: W - x):
        c = g.M(f_(W/2), T, 0).hq(f_(x0), m, p.kh, p.kv).C(f_(x0), CH*.28, f_(x0 + W*.07), CH*.14, f_(x0 + W*.17), H*.6).L(f_(xi), H*.6, 0).L(f_(xi), H*1.0, 0)
        c.C(f_(x0 + V + W*.07), CH*.16 + H*.3, f_(x0 + V), CH*.30, f_(x0 + V), m).vq(f_(W/2), T - H, p.kh, p.kv); g.rect(min(f_(0), f_(xf)), 0, max(f_(0), f_(xf)), H)
    return g


@glyph('Delta')
def Delta(p):
    W = cap(p, 640, 1.9); g = G(p, W, .2, .2); H = p.HC; vee(g, 0, W, CH, p.VC*p.lerp(1, .97, .88), p.lerp(1.1, 1.02, .98), up=-1); g.flipy(CH); g.rect(p.VC*.55, 0, W - p.VC*.55, H, '0000'); return g


@glyph('summation')
def summ(p):
    W = p.w(520, 1.8); g = G(p, W, .5, .4); H = p.HC; w = p.V*1.3; m = CH*.46; T, B = CH, -90; xk = W*.50 + p.V*.2
    c = g.poly([(0, B), (W, B), (W, B + H), (w*1.05, B + H), (xk, (T + B)/2), (w*1.0, T - H), (W*.97, T - H), (W*.97, T), (0, T), (0, T - H*.9), (xk - w*.98, (T + B)/2), (0, B + H*.9)], '111000111000'); return g


@glyph('product')
def prod(p): W = cap(p, 580); g = G(p, W, .8, .8); g.rect(0, CH - p.HC, W, CH); [stem(g, x, p.VC, -90, CH - p.HC*.5, '1100') for x in (W*.09, W*.91 - p.VC)]; return g


@glyph('radical')
def radical(p):
    W = p.w(560, 1.6); g = G(p, W, .3, .2); v = p.H*.98; g.stroke((0, CH*.40), [('L', (W*.17, CH*.40)), ('L', (W*.36, v*.8)), ('L', (W*.66, CH + 40 - v/2)), ('L', (W, CH + 40 - v/2))], v, v, jr=(0, 1, 0)); return g


@glyph('integral')
def integral(p):
    W = p.w(330, 1.2) + 20; g = G(p, W, .3, .3); m = W/2; T, B = CH + 40, -140; h = p.H/2; g.stroke((W, T - h), [('C', (W - (W - m)*.60, T - h), (m, T - 190 + (190 - h)*.60), (m, T - 190)), ('L', (m, B + 190)), ('C', (m, B + 190 - (190 - h)*.60), (m*.60, B + h), (0, B + h))]); return g


@glyph('partialdiff')
def partial(p):
    W = p.w(500); V, H = p.V*1.03, p.H; g = G(p, W, .5, .56); g.ring(0, -p.ov, W, p.xh*.90, V, H); g.stroke((W*.12, ASC - H*.7), [('C', (W*.62, ASC - H*.7), (W - V*.5, p.xh*.98), (W - V*.5, p.xh*.42))], V, H, (1, 0)); return g


@glyph('lozenge')
def lozenge(p):
    W = 440*p.wd(.74, 1, 1.18); g = G(p, W, .5, .5); m = CH/2; h = CH/2 + 20; v = p.H*.95; g.poly([(0, m), (W/2, m - h), (W, m), (W/2, m + h)])
    k_ = v*math.hypot(W/2, h)/h; y_ = v*math.hypot(W/2, h)/(W/2); c = g.M(k_, m, 0, True).L(W/2, m - h + y_, 0).L(W - k_, m, 0).L(W/2, m + h - y_, 0); return g


@glyph('estimated')
def estimated(p): g = GL['e'](p); g.scale(1.15); return g


# ---------------------------------------------------------------- accents: drawn around x = 0, sitting above the x-height
# every accent spans ay(p) upward; the build raises them for capitals
def acc(name):
    def d(f):
        def h(p): g = G(p, 0, 0, 0); f(g, p, p.V*p.lerp(1.0, .88, .70), p.H*p.lerp(1.0, .90, .76)); g.mark = True; return g
        GL[name] = h; return f
    return d


AG = lambda p: p.xh + p.lerp(72, 62, 44)       # bottom of accents above x-height
AW = lambda p: p.wd(.74, 1, 1.16)


@acc('gravecomb')
def a_grave(g, p, v, h):
    y = AG(p); s_ = 78*AW(p)*(p.lerp(1, 1.12, 1.45) if p.rounded else 1); w = v*1.12*(p.lerp(1, .90, .70) if p.rounded else 1); g.poly([(s_*.52 - w*.40 + w*.05, y), (s_*.52 + w*.42, y), (-s_*.62 + w*.62, y + 138), (-s_*.62 - w*.62, y + 138)])


@acc('acutecomb')
def a_acute(g, p, v, h): a_grave(g, p, v, h); g.cons = [c_map(c, lambda x, y: (-x, y)) for c in g.cons]


@acc('uni0302')
def a_circ(g, p, v, h):
    y = AG(p); w = p.lerp(122, 128, 140)*AW(p) + v*.35; H_ = p.lerp(134, 134, 144); t = v*p.lerp(1.18, 1.02, .84); g.poly([(-w, y), (-w + t*1.02, y), (0, y + H_ - h*p.lerp(1.12, 1.0, .82)), (w - t*1.02, y), (w, y), (t*.52, y + H_), (-t*.52, y + H_)], '1101111')


@acc('uni030C')
def a_caron(g, p, v, h): a_circ(g, p, v, h); y = AG(p); g.cons = [c_map(c, lambda a, b_: (a, 2*y + p.lerp(134, 134, 144) - b_)) for c in g.cons]


@acc('tildecomb')
def a_tilde(g, p, v, h): w = p.lerp(280, 288, 310)*AW(p); tilde_at(g, -w/2, AG(p) + p.lerp(62, 66, 72), w, p.lerp(40, 38, 38), p.V*p.lerp(.94, .72, .46), p.H*p.lerp(1, .82, .60))


@acc('uni0308')
def a_dier(g, p, v, h): d = p.V*p.lerp(1.5, 1.14, .84); s_ = p.lerp(94, 99, 122)*p.wd(.72, 1, 1.18); s_ = max(s_, d*.5 + 12); y = doty(p); g.dot(-s_, y, d); g.dot(s_, y, d)


@acc('uni0307')
def a_dot(g, p, v, h): d = p.V*p.lerp(1.55, 1.22, .98); g.dot(0, doty(p), d)


@acc('uni030A')
def a_ring(g, p, v, h): d = p.lerp(186, 200, 236)*p.wd(.84, 1, 1.08); t = h*p.lerp(.92, .78, .66); y = AG(p) - p.lerp(14, 14, 4); g.ring(-d/2, y, d/2, y + d*(1 if p.wdth == 100 else (.96 if p.wdth > 100 else 1.1)), t*1.02, t, kh=.5523, kv=.5523)


@acc('uni0304')
def a_macron(g, p, v, h): w = 132*AW(p); y = AG(p) + 34; g.rect(-w, y, w, y + h)


@acc('uni0306')
def a_breve(g, p, v, h):
    v *= p.lerp(1, .86/.88, .58/.70); h *= p.lerp(1, .92/.95, .70/.85); w = p.lerp(122, 122, 134)*AW(p) + v*.25; y = AG(p); g.stroke((-w + v*.5, y + 128), [('C', (-w + v*.5, y + 128 - (128 - h/2)*.62), (-w*.56, y + h/2), (0, y + h/2)), ('C', (w*.56, y + h/2), (w - v*.5, y + 128 - (128 - h/2)*.62), (w - v*.5, y + 128))], v*p.lerp(.96, .88, .70), h*p.lerp(1, .95, .85))


@acc('uni030B')
def a_hung(g, p, v, h):
    y = AG(p); s_ = 52*AW(p)*(p.lerp(1, 1.10, 1.35) if p.rounded else 1); w = v*1.04*(p.lerp(1, .92, .78) if p.rounded else 1); a_ = p.lerp(66, 66, 74)*AW(p) + v*.24
    for o_ in (-a_, a_): g.poly([(o_ - s_ - w*.42, y), (o_ - s_ + w*.42, y), (o_ + s_ + w*.6, y + 138), (o_ + s_ - w*.6, y + 138)])


@acc('uni0327')
def a_ced(g, p, v, h):
    t = h*p.lerp(.92, .86, .70); k = p.wd(.80, 1, 1.08); f = lambda x, y: (x*k, y)
    e = p.lerp(46, 48, 62); g.stroke(f(0, 6), [('L', f(-6, -e)), ('C', f(54, -e), f(88, -78 - (e - 46)*.4), f(88, -120)), ('C', f(88, -168), f(46, -196), f(-14, -196)), ('L', f(-76, -196))], t, t, (0, 1))


@acc('uni0328')
def a_ogon(g, p, v, h):
    t = p.H*p.lerp(1, .92, .74); k = p.wd(.80, 1, 1.08); f = lambda x, y: (x*k, y)
    g.stroke(f(0, 8), [('C', f(0, -30), f(-64, -62), f(-64, -112)), ('C', f(-64, -166), f(-26, -184), f(22, -184)), ('L', f(66, -184))], t*1.04, t, (0, 1))


@acc('uni0326')
def a_commab(g, p, v, h): d = p.V*p.lerp(1.5, 1.08, .72); comma_at(g, 0, -56, d, p)


@acc('commaaccentabove')
def a_commaa(g, p, v, h): d = p.V*p.lerp(1.5, 1.12, .84); comma_at(g, 0, -62, d, p); T_ = -62; b_ = T_ - d - p.lerp(66, 74, 92); y = AG(p); g.cons = [c_map(c, lambda a, q: (-a, y + (T_ - q))) for c in g.cons]


@acc('caronalt')
def a_calt(g, p, v, h): d = p.V*p.lerp(1.5, 1.10, .74); comma_at(g, 0, ASC, d, p)


# ---------------------------------------------------------------- old joined characters in the fixed cell
def loose(p): q = P.__new__(P); q.__dict__.update(p.__dict__); q.mono = False; return q


def ij_mono(p):
    q = loose(p); g = G(p, 0); a, b = GL['i'](q), GL['j'](q); g.add(a); b.shift(-getattr(b, 'off', 0)); x = p.V + p.lerp(190, 150, 104); g.add(b, x); g.W = x + p.V; return g


def IJ_mono(p):
    g = G(p, 0); j_ = GL['J'](p); j_.scale(p.lerp(.72, .72, .74), 1); g.rect(0, 0, p.VC*p.lerp(1, .92, .74), CH); x = p.VC*p.lerp(1, .92, .74) + p.lerp(74, 62, 30); g.add(j_, x); g.W = x + j_.W; return g


def ldot_mono(p):
    g = GL['l'](p); d = dotd(p)*p.lerp(1, .95, .74); x = p.lerp(440, 428, 452); g.dot(x, CH*.47, d); g.W = max(g.W, x + d/2); return g


def Ldot_mono(p): g = GL['L'](p); d = dotd(p)*p.lerp(1, .95, .84); g.dot(p.VC + (g.W - p.VC)*.60, CH*.47, d); return g


def napos_mono(p):
    g = G(p, 0); n_, k = GL['n'](p), GL['quoteright'](p); n_.scale(p.lerp(.86, .84, .80), 1); k.scale(p.lerp(.9, .8, .66), p.lerp(1, 1, .92), 0, p.lerp(0, 0, ASC*.08)); x = k.W*p.lerp(.62, .72, .74); g.add(k, 0); g.add(n_, x); g.W = x + n_.W; return g


MONO = {'uni0133': ij_mono, 'uni0132': IJ_mono, 'uni0140': ldot_mono, 'uni013F': Ldot_mono, 'uni0149': napos_mono}
