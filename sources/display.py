"""Builds Tantau Display from Tantau.   python display.py [roman italic]

Display has the letters, features and axes of Tantau, but is set narrower and with
spacing that follows the font size: open at 9 px, tight at 80 px. Everything it needs
is in the variable fonts next to it and in the few numbers below, in 1/1000 em.
"""
import io, os, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools import varLib
from fontTools.varLib import instancer
from build import ROOT, S, VERSION, OPSZ, FAMILY, MARKS, FIGS, PAIRS, instances, stat, save

NAME = 'Tantau Display'
# width of each letter in per cent of Tantau's, at normal width
WIDTH = dict(zip('abcdefghijklmnopqrstuvwxyz', (90, 94, 92, 94, 87, 89, 94, 94, 94, 88, 92, 94, 96, 94, 89, 94, 94, 94, 93, 90, 94, 96, 88, 93, 97, 91)))
WIDTH.update(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', (94, 92, 94, 94, 93, 96, 91, 99, 94, 92, 90, 98, 95, 94, 91, 91, 91, 92, 94, 97, 97, 94, 88, 94, 94, 91)))
WIDTH.update(zip('0123456789', (91, 99, 88, 91, 96, 90, 92, 94, 93, 92)))
REST = 94
# drawing for small text (17) and for large sizes (28): size of lowercase, stem weight of Regular,
# room added around capitals, figures and signs, width of the space, extra room in Bold, tracking
SMALL = dict(low=.99, regular=400, room=dict(g=12, z=22, s=8, k=0), space=250, bold=7, fit=-20)
LARGE = dict(low=.976, regular=425, room=dict(g=8, z=14, s=8, k=0), space=216, bold=2, fit=0)
# single signs that sit too tight or too loose in Tantau's own spacing
ROOM = {'W': 12, 'w': 12, 'z': 8, 'x': 4, '1': 12, '(': 16, ')': 16, '[': 10, ']': 10, '/': -30, '\\': -30, ':': -14, ';': -14}
# letter spacing by font size in px
SPACING = {9: 44, 12: 26, 14: 18, 17: 10, 19: 8, 21: 6, 28: 1, 36: -2, 50: -5, 64: -7, 80: -9}
STEPS = (9, 17, 21, 80)          # sizes drawn at every weight and width; the others only add spacing
AVAR = [(100, 100), (200, 172), (300, 276), (400, 400), (500, 528), (600, 636), (700, 728), (900, 900)]

base = lambda c: {'ı': 'i', 'ȷ': 'j'}.get(c, unicodedata.normalize('NFD', c)[0])
kind = lambda c: 'g' if c.isupper() else 'k' if c.islower() else 'z' if c.isdigit() else 's'


def width(w, axis):
    """a letter's width on Tantau's axis; the ends of the axis stay inside Tantau's range"""
    if axis == 100: return w
    return max(62.5, 62.5 + (w - 90) * .5) if axis < 100 else min(125, 118 + (w - REST) * .7)


@lru_cache(None)
def load(file):
    return TTFont(f'{ROOT}/fonts/variable/{file}[opsz,wdth,wght].ttf')


@lru_cache(None)
def cut(file, **loc):
    h = io.BytesIO(); instancer.instantiateVariableFont(TTFont(f'{ROOT}/fonts/variable/{file}[opsz,wdth,wght].ttf'), loc, overlap=instancer.OverlapMode.KEEP_AND_DONT_SET_FLAGS).save(h); return h.getvalue()


@lru_cache(None)
def gset(file, wght, wdth, opsz):
    return load(file).getGlyphSet(location=dict(wght=wght, wdth=wdth, opsz=opsz))


@lru_cache(None)
def advances(wght, wdth, opsz):
    """advance widths of the upright in one go"""
    gs = gset('Tantau', wght, wdth, opsz); return {n: gs[n].width for n in gs.keys()}


def master(args):
    """one static master, spacing taken from the upright so both styles set alike"""
    fam, wg, wd, px = args; file = FAMILY[fam][2]; char = {n: chr(u) for u, n in reversed(sorted(load('Tantau').getBestCmap().items()))}
    d = SMALL if px <= 17 else LARGE; op = 17 if px <= 17 else 28
    stem = {100: 100, 400: d['regular'], 900: 900}[wg]; t = SPACING[px] + d['fit']
    F = TTFont(io.BytesIO(cut(file, wght=stem, wdth=width(REST, wd), opsz=op))); old = dict(F['hmtx'].metrics); glyf = F['glyf']; new, dxs = {}, {}
    fat = min(1, max(-1, (wg - 400) / 300))*d['bold'] if wg > 400 else 0
    marks = set(MARKS.values()) | {'commaaccentabove', 'caronalt'}
    def setting(n):
        c = char.get(n) or char.get(n.split('.')[0]); b = base(c) if c and c.isalnum() and ord(c) < 0x1F00 else None
        if n in marks: b = c = None
        g = kind(b) if b in WIDTH else kind(c) if c and c.isalpha() else 's'
        return b, c, g, width(WIDTH.get(b, REST), wd), d['low'] if g == 'k' else .99
    order = F.getGlyphOrder()
    room = lambda b, c, g: (d['room'][g] + ROOM.get(b if b in ROOM else c, 0) + fat) * {62.5: .7, 100: 1, 125: 1.1}[wd]
    for n in order:
        b, c, g, w, k = setting(n); own = advances(stem, w, op)[n]; adv = own*k
        small = n.endswith(('.sups', '.subs', '.numr', '.dnom'))
        if n in marks or n == 'uni200B': dx, adv = 0, 0
        elif n == 'space' or n == 'uni202F': dx = 0; adv = (d['space']*{62.5: .74, 100: 1, 125: 1.18}[wd] + t)*S*(.6 if n == 'uni202F' else 1)
        elif c in ('\u2003', '\u2002', '\u2009', '\u200A') or n == '.notdef': dx = 0; adv = own
        else:
            r = (room(b, c, g) if not small else 0)*S; dx = r/2; adv += r + t*S
        new[n] = [adv, w]; dxs[n] = dx
    # figures of equal width share the average of zero and the widest one
    tw = (new['zero'][0] + max(new[f][0] for f in FIGS if f != 'one'))/2
    for f in FIGS + ['zero.zero']: new[f + '.tnum'][0] = tw; dxs[f + '.tnum'] = None
    new['uni2007'][0] = tw
    for n, (a, b, j) in PAIRS.items(): new[n][0] = new[a][0] + new[b][0] - j*36*S*(1 + (b == 'periodcentered'))
    out = {}
    for n in order:
        b, c, g, w, k = setting(n); gs = gset(file, stem, w, op); G = glyf[n]
        if n.endswith('.tnum'):
            f = n[:-5]; q = TTGlyphPen(gs)
            q.addComponent(f, (1, 0, 0, 1, round((tw - new[f][0])/2 + t*S/2), 0)); out[n] = q.glyph(); continue
        if G.isComposite():
            r = Rec(gs, n); q = TTGlyphPen(gs)
            for i, (m, x, y) in enumerate(r.parts):
                base_dx = dxs[r.parts[0][0]] if i == 0 else 0; dy = 0
                if i and g == 'k' and m in marks and m not in ('uni0326', 'uni0327', 'uni0328'): dy = (k - .99)*600*S      # accents follow the height of the lowercase
                x = x*k + dxs[n] - base_dx
                if n in PAIRS: x = i*(new[r.parts[0][0]][0] - PAIRS[n][2]*36*S)
                q.addComponent(m, (1, 0, 0, 1, round(x), round(y*k + dy)))
            out[n] = q.glyph()
        else:
            r = DecomposingRecordingPen(gs); gs[n].draw(r); q = TTGlyphPen(None); r.replay(TransformPen(q, (k, 0, 0, k, dxs[n] or 0, 0))); out[n] = q.glyph()
    # accents placed by the shaper follow the letter's new width
    for lk in F['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if st.LookupType == 4:
                for n, rec in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                    w0 = old[n][0]; f = advances(stem, new[n][1], op)[n]/max(1, w0)
                    for a in rec.BaseAnchor:
                        if a: a.XCoordinate = round(a.XCoordinate*f*setting(n)[4] + (dxs[n] or 0)); a.YCoordinate = round(a.YCoordinate*setting(n)[4])
    for n, q in out.items(): glyf[n] = q
    for n in order: glyf[n].recalcBounds(glyf); F['hmtx'][n] = (max(0, round(new[n][0])), getattr(glyf[n], 'xMin', 0) or 0)
    F['OS/2'].sxHeight = glyf['x'].yMax; F['OS/2'].sCapHeight = glyf['H'].yMax
    for x in ('STAT', 'MVAR', 'avar', 'DSIG', 'HVAR'):
        if x in F: del F[x]
    h = io.BytesIO(); F.save(h); return h.getvalue()


class Rec:
    """components of a glyph at a place in the design space"""
    def __init__(r, gs, n): r.parts = []; gs[n].draw(r)
    def addComponent(r, n, m, **k): r.parts.append((n, m[4], m[5]))
    def addVarComponent(r, *a): raise NotImplementedError


def build(fam):
    ds = DesignSpaceDocument()
    for tag, name, a, b, c, mp in (('wght', 'Weight', 100, 400, 900, AVAR), ('wdth', 'Width', 62.5, 100, 125, []), ('opsz', 'Optical Size', *OPSZ, [])):
        x = AxisDescriptor(); x.tag, x.name, x.minimum, x.default, x.maximum, x.map = tag, name, a, b, c, mp; ds.addAxis(x)
    full = {(w, d, o) for w in (100, 400, 900) for d in (62.5, 100, 125) for o in STEPS + (28,)}
    locs = sorted(full | {(400, 100, o) for o in SPACING}, key=lambda l: (l != (400, 100, 28), l))
    with ProcessPoolExecutor(4) as pool: fonts = list(pool.map(master, [(fam, *l) for l in locs], chunksize=5))
    for l, f in zip(locs, fonts):
        s = SourceDescriptor(); s.font = TTFont(io.BytesIO(f)); s.name = str(l); s.location = {'Weight': l[0], 'Width': l[1], 'Optical Size': l[2]}; ds.addSource(s)
    instances(ds, NAME, 'TantauDisplay', ' Italic' if fam == 'italic' else '', True, True)
    vf, _, _ = varLib.build(ds)
    file = 'Tantau-Display' + ('-Italic' if fam == 'italic' else ''); suffix = ' Italic' if fam == 'italic' else ''
    put = lambda i, s: vf['name'].setName(s, i, 3, 1, 0x409); style = 'Italic' if suffix else 'Regular'
    put(1, NAME); put(2, style); put(3, f'{VERSION};TNTU;{file}'); put(4, NAME + suffix); put(6, 'TantauDisplay-' + style)
    stat(vf, fam, True, True); put(25, 'TantauDisplay' + suffix.strip())
    return save(vf, file, len(locs))


if __name__ == '__main__':
    fams = sys.argv[1:] or ['roman', 'italic']
    for f in fams: print(build(f))
