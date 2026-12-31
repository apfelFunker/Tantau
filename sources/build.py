"""Builds the Tantau variable fonts.   python build.py [roman italic rounded mono]"""
import os, sys, unicodedata, math
from concurrent.futures import ProcessPoolExecutor
from fontTools.cu2qu import curves_to_quadratic
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program
from fontTools import varLib
from engine import *
import letters, symbols
from letters import GL
from kerning import kern_feature

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 2; UPM = 1000*S; VERSION = '1.200'
SK = math.tan(math.radians(9.4))
WEIGHTS = [('Ultralight', 100), ('Thin', 200), ('Light', 300), ('Regular', 400), ('Medium', 500), ('Semibold', 600), ('Bold', 700), ('Heavy', 800), ('Black', 900)]
OPSZ = (9, 28, 80)   # Tantau is drawn for 17 to 28 and keeps those shapes below and above
WIDTHS = [('Compressed', 62.5), ('Condensed', 78), ('', 100), ('Expanded', 125)]

CMAP = {c: c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'}
CMAP.update(zip('0123456789', symbols.FIG))
CMAP.update({'.': 'period', ',': 'comma', ':': 'colon', ';': 'semicolon', '…': 'ellipsis', '·': 'periodcentered', '•': 'bullet', '!': 'exclam', '¡': 'exclamdown',
 '?': 'question', '¿': 'questiondown', "'": 'quotesingle', '"': 'quotedbl', '‘': 'quoteleft', '’': 'quoteright', '“': 'quotedblleft', '”': 'quotedblright', '‚': 'quotesinglbase', '„': 'quotedblbase',
 '‹': 'guilsinglleft', '›': 'guilsinglright', '«': 'guillemotleft', '»': 'guillemotright', '-': 'hyphen', '\u00ad': 'hyphen', '\u2010': 'hyphen', '\u2011': 'hyphen', '–': 'endash', '—': 'emdash', '_': 'underscore',
 '/': 'slash', '\\': 'backslash', '|': 'bar', '¦': 'brokenbar', '(': 'parenleft', ')': 'parenright', '[': 'bracketleft', ']': 'bracketright', '{': 'braceleft', '}': 'braceright',
 '+': 'plus', '−': 'minus', '=': 'equal', '≠': 'notequal', '±': 'plusminus', '×': 'multiply', '÷': 'divide', '<': 'less', '>': 'greater', '≤': 'lessequal', '≥': 'greaterequal', '~': 'asciitilde', '≈': 'approxequal',
 '¬': 'logicalnot', '^': 'asciicircum', '∞': 'infinity', '°': 'degree', '*': 'asterisk', '#': 'numbersign', '%': 'percent', '‰': 'perthousand', '&': 'ampersand', '@': 'at', '§': 'section', '¶': 'paragraph',
 '©': 'copyright', '®': 'registered', '™': 'trademark', '€': 'Euro', '$': 'dollar', '¢': 'cent', '£': 'sterling', '¥': 'yen', '¤': 'currency', '†': 'dagger', '‡': 'daggerdbl',
 '→': 'arrowright', '↑': 'arrowup', '←': 'arrowleft', '↓': 'arrowdown', '↗': 'uni2197', '↖': 'uni2196', '↙': 'uni2199', '↘': 'uni2198', '↔': 'arrowboth', '↕': 'arrowupdn', '✓': 'checkmark', '⌘': 'command',
 '⁄': 'fraction', '∕': 'fraction', '½': 'onehalf', '¼': 'onequarter', '¾': 'threequarters', '⅓': 'onethird', '⅔': 'twothirds', '⅛': 'oneeighth', '⅜': 'threeeighths', '⅝': 'fiveeighths', '⅞': 'seveneighths',
 'ª': 'ordfeminine', 'º': 'ordmasculine', 'ß': 'germandbls', 'ẞ': 'uni1E9E', 'æ': 'ae', 'œ': 'oe', 'Æ': 'AE', 'Œ': 'OE', 'ø': 'oslash', 'Ø': 'Oslash', 'ð': 'eth', 'þ': 'thorn', 'Þ': 'Thorn', 'Ð': 'Eth',
 'đ': 'dcroat', 'Đ': 'Dcroat', 'ħ': 'hbar', 'Ħ': 'Hbar', 'ŧ': 'tbar', 'Ŧ': 'Tbar', 'ł': 'lslash', 'Ł': 'Lslash', 'ŋ': 'eng', 'Ŋ': 'Eng', 'ĸ': 'kgreenlandic', 'ı': 'dotlessi', 'ȷ': 'dotlessj',
 'µ': 'mu', 'μ': 'mu', 'π': 'pi', 'Ω': 'Omega', '\u2126': 'Omega', 'Δ': 'Delta', '∆': 'Delta', '∑': 'summation', '∏': 'product', '√': 'radical', '∫': 'integral', '∂': 'partialdiff', '◊': 'lozenge', '℮': 'estimated', 'ʼ': 'quoteright', '′': 'minute', '″': 'second', '№': 'numero'})
GL['Dcroat'] = GL['Eth']
for i, c in enumerate('⁰¹²³⁴⁵⁶⁷⁸⁹'): CMAP[c] = symbols.FIG[i] + '.sups'
for i, c in enumerate('₀₁₂₃₄₅₆₇₈₉'): CMAP[c] = symbols.FIG[i] + '.subs'

MARKS = {0x300: 'gravecomb', 0x301: 'acutecomb', 0x302: 'uni0302', 0x303: 'tildecomb', 0x304: 'uni0304', 0x306: 'uni0306', 0x307: 'uni0307', 0x308: 'uni0308', 0x30A: 'uni030A',
         0x30B: 'uni030B', 0x30C: 'uni030C', 0x326: 'uni0326', 0x327: 'uni0327', 0x328: 'uni0328'}
BELOW = {'uni0326', 'uni0327', 'uni0328'}
SPACING = {'`': 'gravecomb', '´': 'acutecomb', 'ˆ': 'uni0302', '˜': 'tildecomb', '¯': 'uni0304', 'ˉ': 'uni0304', '˘': 'uni0306', '˙': 'uni0307', '¨': 'uni0308', '˚': 'uni030A', '˝': 'uni030B', 'ˇ': 'uni030C', '¸': 'uni0327', '˛': 'uni0328'}
SPNAME = dict(zip(SPACING, 'grave acute circumflex tilde macron uni02C9 breve dotaccent dieresis ring hungarumlaut caron cedilla ogonek'.split()))


def composites():
    out = {}
    pts = list(range(0xC0, 0x180)) + [0x1CD, 0x1CE, 0x1CF, 0x1D0, 0x1D1, 0x1D2, 0x1D3, 0x1D4, 0x1E6, 0x1E7, 0x218, 0x219, 0x21A, 0x21B, 0x1E80, 0x1E81, 0x1E82, 0x1E83, 0x1E84, 0x1E85, 0x1EF2, 0x1EF3, 0x1E02, 0x1E03, 0x1E0A, 0x1E0B, 0x1E1E, 0x1E1F, 0x1E40, 0x1E41, 0x1E56, 0x1E57, 0x1E60, 0x1E61, 0x1E6A, 0x1E6B, 0x1EBC, 0x1EBD, 0x1EF8, 0x1EF9]
    for u in pts:
        c = chr(u); d = unicodedata.normalize('NFD', c)
        if len(d) == 2 and ord(d[1]) in MARKS:
            b, m = d[0], MARKS[ord(d[1])]
            if m == 'uni0327' and b in 'GKLNRgklnr': m = 'uni0326'
            if c == 'ģ': m = 'commaaccentabove'
            if c in 'ďľťĽ': m = 'caronalt'
            if m not in BELOW: b = {'i': 'dotlessi', 'j': 'dotlessj'}.get(b, b)
            out['uni%04X' % u] = (b, m, c)
    return out


COMP = composites()
FIGS = symbols.FIG
# characters made of two letters: first, second, how far they move together
PAIRS = {'uni0132': ('I', 'J', 0), 'uni0133': ('i', 'j', 0), 'uni0140': ('l', 'periodcentered', .5), 'uni0149': ('quoteright', 'n', .4)}
CASE = ['hyphen', 'endash', 'emdash', 'guilsinglleft', 'guilsinglright', 'guillemotleft', 'guillemotright', 'colon', 'periodcentered', 'bullet', 'at', 'parenleft', 'parenright', 'bracketleft', 'bracketright', 'braceleft', 'braceright', 'exclamdown', 'questiondown', 'arrowright', 'arrowleft', 'arrowup', 'arrowdown', 'arrowboth', 'arrowupdn', 'uni2196', 'uni2197', 'uni2198', 'uni2199', 'semicolon']
SS1 = [n for n, (b, m, c) in COMP.items() if b == 'a']
TOPX = {'dotlessi': None, 'dotlessj': None, 'l': None, 'C': .53, 'G': .525, 'c': .53, 'e': .505, 'a': .50, 'J': .72, 'h': None, 'n': .52, 'r': .56, 'R': .47, 'E': .53, 't': None, 'D': .46, 'd': .46, 'L': None, 'S': .505, 'b': .55, 'P': .47, 'p': .53, 'F': .52, 'B': .48, 'y': .5, 'Z': .51, 'k': None}


def anchor(b, g, p, mark):
    """position of an accent on a base glyph in the glyph's own frame"""
    W, V = g.W, p.V; capital = b[0].isupper(); lift = 0
    if capital: lift = CH - p.xh - p.lerp(6, 12, 14) + (p.ov if b in 'CGOQS' else 0)
    if capital and mark in ('uni0308', 'uni0307'): lift -= p.lerp(41, 26, 26)
    if not capital and b in ('h', 'l', 'k', 'b', 'd'): lift = ASC - p.xh - 8
    if mark == 'caronalt':
        d = p.V*p.lerp(1.5, 1.10, .74); gap = p.SB*.62
        if b == 'L': return (p.VC + max(d*.5 + gap*1.2, (W - p.VC)*.44), CH - ASC)
        return ((440*.36 + V + p.lerp(20, 20, 24) if b == 'l' and p.mono else W if b in 'dl' else g.stemx + V) + d*.5 + gap, 0 if b != 't' else p.lerp(0, 0, 24))
    if mark == 'uni0328':
        x = {'a': W - p.H*p.lerp(1, .92, .74)*.52, 'a.ss01': W - p.H*p.lerp(1, .92, .74)*.52, 'e': W*.62, 'A': W - p.VC*p.wd(.62, .70, .70) if p.rounded else W - p.H*p.lerp(1, .92, .74)*.52 - 3, 'E': W*.74, 'I': W*.5, 'i': W*.5, 'dotlessi': W*.5, 'U': W*.56, 'u': W - p.H*p.lerp(1, .92, .74)*.52}.get(b, W*.55); return (x, 0)
    if mark in BELOW: return ({'C': .53, 'c': .53, 'r': None, 'k': .52, 'K': .5, 'L': .53, 'G': .53, 't': None, 'N': .5}.get(b, .5), 0) if False else (
        {'r': V/2 if not p.mono else W*.36, 't': getattr(g, 'stemx', 0) + V + 40, 'l': W/2, 'T': W/2}.get(b, W*{'C': .53, 'c': .53, 'L': .53, 'G': .53}.get(b, .5)), 0)
    f = TOPX.get(b, .5)
    if f is None:
        if b == 'dotlessi': x = V/2 if not p.mono else W*.5 + 8
        elif b == 'dotlessj': x = W - V/2
        elif b in 'hkL': x = (p.VC if b == 'L' else V)/2 + (W*.06 if b == 'L' else 0)
        elif b == 't': x = g.stemx + V*.5; lift = p.lerp(150, 146, 134)
        elif b == 'l' and p.mono: x = 440*.36 + V/2
        else: x = W/2
    else: x = W*f
    return x, lift


def draw_master(args):
    """all outlines of one master: name -> (segments per contour, advance) plus composites"""
    fam, wg, wd, op = args
    p = P(wg, wd, op, mono=fam == 'mono', rounded=fam == 'rounded'); sk = p.sk = SK if fam == 'italic' else 0; sx = -p.xh/2*sk
    simple, comp, box = {}, {}, {}
    for n, f in {**GL, **(symbols.MONO if p.mono else {})}.items():
        g = f(p); mark = getattr(g, 'mark', False); off = getattr(g, 'off', 0)
        if n == 'zero' and p.mono: g = GL['zero.zero'](p)
        if mark: dx, adv = 0, 0
        elif p.mono: dx, adv = (600 - g.W)/2 + (off*0), 600
        else:
            tuck = lambda k: k*p.SB - (p.V*.17 if p.rounded and .05 < k < .25 and n not in ('seven', 'f', 't', 'r') else 0)   # round ends of diagonals pull in
            dx = tuck(g.l) - off; adv = dx + g.W + tuck(g.r)
        g.shift(dx); box[n] = (g, dx, adv)
        simple[n] = (finish(g.cons, p, sk), adv)
        if sk and not mark: simple[n] = ([[(t, tuple((x + sx, y) for x, y in q)) for t, q in s] for s in simple[n][0]], adv)
    def at(b, m):
        g, dx, adv = box[b]; x, y = anchor(b, g, p, m); return (x + dx + y*sk + sx, y)
    def compose(b, m):
        g, dx, adv = box[b]; a = adv
        if m == 'caronalt' and not p.mono and b in 'dlt': a = adv + p.V*p.lerp(1.5, 1.10, .74) + p.SB*(.10 if b != 't' else -.2)
        if b in ('dotlessi', 'I') and m in ('uni0308', 'uni0302', 'tildecomb', 'uni0304') and not p.mono:
            a = adv + (p.lerp(30, 50, 80) if b != 'I' else p.lerp(20, 40, 60))*p.wd(.74, 1, 1.16); return ([(b, a/2 - adv/2, 0), (m, at(b, m)[0] + a/2 - adv/2, at(b, m)[1])], a)
        return ([(b, 0, 0), (m, *at(b, m))], a)
    for n, (b, m, c) in COMP.items():
        comp[n] = compose(b, m)
        if n in SS1: comp[n + '.ss01'] = compose('a.ss01', m)
    for c, m in SPACING.items():
        w = 300 if not p.mono else 600; comp[SPNAME[c]] = ([(m, w/2 + sx, 0)], w)
    comp['Idot'] = comp['uni0130']
    if not p.mono:                                       # old joined characters, set from their two letters
        for n, (a, b, k) in PAIRS.items(): comp[n] = ([(a, 0, 0), (b, box[a][2] - k*p.SB, 0)], box[a][2] + box[b][2] - 2*k*p.SB*(b == 'periodcentered'))
        g, dx, adv = box['L']; q, qx, qa = box['periodcentered']; comp['uni013F'] = ([('L', 0, 0), ('periodcentered', dx + p.VC + (g.W - p.VC)*.58 - qa/2 + 40*sk, 40)], adv)
    for n in CASE:
        dy = {'exclamdown': CH - p.xh, 'questiondown': CH - p.xh, 'colon': (CH - p.xh)/2, 'periodcentered': 72, 'bullet': 56, 'at': 72, 'semicolon': (CH - p.xh)/2}.get(n, 22 if n[:5] == 'arrow' or n[:5] == 'uni21' or (p.mono and n in ('hyphen', 'endash', 'emdash')) else (CH - p.xh)/2 if n[0] in 'hge' else 51)
        comp[n + '.case'] = ([(n, dy*sk, dy)], box[n][2])
    if not p.mono:
        tw = max(box[f][2] for f in FIGS if f != 'one'); tw = box['zero'][2]*.5 + tw*.5
        for f in FIGS:
            g, dx, adv = box[f]; comp[f + '.tnum'] = ([(f, (tw - adv)/2 + (-g.W*.06 if f == 'one' else 0), 0)], tw)
        comp['zero.zero.tnum'] = ([('zero.zero', (tw - box['zero'][2])/2, 0)], tw)
    sp = 600 if p.mono else (236 + p.lerp(0, 0, -12))*p.wd(.72, 1, 1.20) + (12 if p.text else 0)
    simple['space'] = ([], sp); fw = box['zero'][2] if p.mono else comp['zero.tnum'][1]
    for n, w in dict(uni2003=1000, uni2002=500, uni2009=200, uni200A=100, uni202F=sp*.6, uni2007=fw).items(): simple[n] = ([], 600 if p.mono else w)
    simple['uni200B'] = ([], 0)
    # .notdef
    W = 500 if not p.mono else 440; g = G(p, W); t = 50; g.rect(0, 0, W, CH); g.M(t, t, 1, True).L(W - t, t).L(W - t, CH - t).L(t, CH - t); g.shift(50 if not p.mono else 80)
    simple['.notdef'] = (finish(g.cons, p, 0), W + 100 if not p.mono else 600)
    marks = {b: {k: at(b, k) for k in ('uni0308', 'uni0327', 'uni0328')} for b in list('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghklmnopqrstuvwxyz') + ['dotlessi', 'dotlessj', 'a.ss01']}
    for b in ('l', 'i', 'j', 'oslash', 'ae', 'oe', 'germandbls', 'dcroat', 'hbar', 'eth', 'thorn', 'Oslash', 'AE', 'OE', 'uni1E9E'): marks[b] = {k: at(b, k) for k in ('uni0308', 'uni0327', 'uni0328')}
    for n, (b, m, c) in COMP.items():
        up = 0 if m in BELOW or m == 'caronalt' else 172; marks[n] = {k: at(b, k) for k in ('uni0308', 'uni0327', 'uni0328')}; t = marks[n]['uni0308']; marks[n]['uni0308'] = (t[0] + up*sk, t[1] + up)
        if n in SS1: marks[n + '.ss01'] = {k: (at('a.ss01', k)[0] + (up*sk if k == 'uni0308' else 0), at('a.ss01', k)[1] + (up if k == 'uni0308' else 0)) for k in ('uni0308', 'uni0327', 'uni0328')}
    kern = kern_feature(p, box, COMP, SS1) if not p.mono else ''
    return dict(p=(wg, wd, op), simple=simple, comp=comp, marks=marks, kern=kern, xh=p.xh, V=p.V, H=p.H)


def quadratics(masters):
    """convert every curve for all masters at once so the point count agrees"""
    res = [dict() for _ in masters]
    for n in masters[0]['simple']:
        con = [m['simple'][n][0] for m in masters]; outs = [[] for _ in masters]
        for ci in range(len(con[0])):
            nseg = {len(c[ci]) for c in con}; assert len(nseg) == 1, (n, ci, nseg)
            paths = [[('M', [tuple(v*S for v in c[ci][0][1][0])])] for c in con]
            for si in range(len(con[0][ci])):
                sg = [c[ci][si] for c in con]; assert len({s[0] for s in sg}) == 1, (n, ci, si)
                if sg[0][0] == 'L':
                    for q, s in zip(paths, sg): q.append(('L', [tuple(v*S for v in s[1][1])]))
                else:
                    cur = [[tuple(v*S for v in pt) for pt in s[1]] for s in sg]
                    for q, s in zip(paths, curves_to_quadratic(cur, [.9]*len(cur))): q.append(('Q', [tuple(z) for z in s[1:]]))
            for o, q in zip(outs, paths): o.append(q)
        for r, o in zip(res, outs): r[n] = o
    return res


def features(m, fam):
    f = ['languagesystem DFLT dflt; languagesystem latn dflt; languagesystem latn ROM; languagesystem latn MOL;']
    a = lambda s: f.append(s); mono = fam == 'mono'
    figs = ' '.join(FIGS)
    if not mono:
        a('feature locl { script latn; language ROM; sub uni015E by uni0218; sub uni015F by uni0219; sub uni0162 by uni021A; sub uni0163 by uni021B; language MOL; sub uni015E by uni0218; sub uni015F by uni0219; sub uni0162 by uni021A; sub uni0163 by uni021B; } locl;')
    a('@TOP = [' + ' '.join(v for v in MARKS.values() if v not in BELOW) + '];')
    a("lookup SOFT { sub uni012F by dotlessi uni0328; } SOFT; feature ccmp { lookup I { sub i' @TOP by dotlessi; sub j' @TOP by dotlessj; } I; lookup O { sub uni012F' lookup SOFT @TOP; } O; } ccmp;")
    ss1 = 'a ' + ' '.join(SS1); ss1b = 'a.ss01 ' + ' '.join(n + '.ss01' for n in SS1)
    a(f'@FIG = [{figs}];')
    a('feature sups { sub @FIG by [' + ' '.join(x + '.sups' for x in FIGS) + ']; } sups;'); a('feature subs { sub @FIG by [' + ' '.join(x + '.subs' for x in FIGS) + ']; } subs;')
    a('feature sinf { sub @FIG by [' + ' '.join(x + '.subs' for x in FIGS) + ']; } sinf;')
    a('@NUM = [' + ' '.join(x + '.numr' for x in FIGS) + ']; @DEN = [' + ' '.join(x + '.dnom' for x in FIGS) + '];')
    a("feature numr { sub @FIG by @NUM; } numr; feature dnom { sub @FIG by @DEN; } dnom;")
    a("feature frac { lookup F0 { sub @FIG slash' @FIG by fraction; } F0; lookup F1 { rsub @FIG' [fraction @NUM] by @NUM; } F1; lookup F2 { sub [fraction @DEN] @FIG' by @DEN; } F2; } frac;")
    a('feature ordn { sub [a A] by ordfeminine; sub [o O] by ordmasculine; } ordn;')
    if not mono:
        a('feature tnum { sub [' + figs + ' zero.zero] by [' + ' '.join(x + '.tnum' for x in FIGS) + ' zero.zero.tnum]; } tnum;')
        a('feature zero { sub zero by zero.zero; sub zero.tnum by zero.zero.tnum; } zero;')
        a("feature calt { sub [@FIG " + ' '.join(x + '.tnum' for x in FIGS) + "] colon' [@FIG " + ' '.join(x + '.tnum' for x in FIGS) + "] by colon.case; } calt;")
    a('feature case { sub [' + ' '.join(CASE) + '] by [' + ' '.join(x + '.case' for x in CASE) + ']; } case;')
    a(f'feature ss01 {{ featureNames {{ name "Single-storey a"; }}; sub [{ss1}] by [{ss1b}]; }} ss01;')
    if not mono: a('feature ss02 { featureNames { name "l with tail"; }; sub l by l.ss02; } ss02;')
    r = lambda v: round(v*S)
    if m['kern']: a(m['kern'])
    q = m['xh']
    for v in MARKS.values(): a(f"markClass {v} <anchor 0 {0 if v in BELOW else r(q)}> @{'B' if v in ('uni0326', 'uni0327') else 'O' if v == 'uni0328' else 'T'}MARK;")
    a('feature mark {')
    for b, d in m['marks'].items():
        t, c, o = d['uni0308'], d['uni0327'], d['uni0328']; a(f"pos base {b} <anchor {r(t[0])} {r(t[1] + q)}> mark @TMARK <anchor {r(c[0])} 0> mark @BMARK <anchor {r(o[0])} 0> mark @OMARK;")
    a('} mark;')
    a('feature mkmk {'); [a(f'pos mark {v} <anchor {r(172*(SK if fam == "italic" else 0))} {r(q + 172)}> mark @TMARK;') for v in MARKS.values() if v not in BELOW]; a('} mkmk;')
    a('table GDEF { GlyphClassDef , , [' + ' '.join(MARKS.values()) + '], ; } GDEF;'); return '\n'.join(f)


def ttf(m, paths, fam, names):
    order = ['.notdef', 'space'] + sorted(n for n in list(m['simple']) + list(m['comp']) if n not in ('.notdef', 'space', 'Idot'))
    fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(order)
    cm = {0x20: 'space', 0xA0: 'space', 0x2003: 'uni2003', 0x2002: 'uni2002', 0x2009: 'uni2009', 0x200A: 'uni200A', 0x202F: 'uni202F', 0x2007: 'uni2007', 0x200B: 'uni200B'}
    cm.update({ord(c): n for c, n in CMAP.items()}); cm.update({int(n[3:], 16): n for n in COMP}); cm.update({int(n[3:], 16): n for n in [*PAIRS, 'uni013F', 'uni017F'] if n in m['comp'] or n in m['simple']}); cm.update({ord(c): SPNAME[c] for c in SPACING}); cm.update(MARKS)
    fb.setupCharacterMap(cm); gl = {}; hm = {}
    for n in order:
        pen = TTGlyphPen({k: None for k in order})
        if n in m['simple']:
            adv = m['simple'][n][1]
            for c in paths[n]:
                pen.moveTo(c[0][1][0]); [pen.lineTo(q[0]) if t == 'L' else pen.qCurveTo(*q) for t, q in c[1:]]; pen.closePath()
        else:
            cs, adv = m['comp'][n]
            for b, dx, dy in cs: pen.addComponent(b, (1, 0, 0, 1, round(dx*S), round(dy*S)))
        gl[n] = pen.glyph(); hm[n] = round(adv*S)
    if fam == 'mono': hm = {n: (0 if n in MARKS.values() or n in ('commaaccentabove', 'caronalt', 'uni200B') else 1200) for n in hm}
    fb.setupGlyf(gl); g = fb.font['glyf']; fb.setupHorizontalMetrics({n: (w, getattr(g[n], 'xMin', 0) or 0) for n, w in hm.items()})
    A, D = 960*S, -240*S; it = fam == 'italic'
    fb.setupHorizontalHeader(ascent=A, descent=D, lineGap=0, caretSlopeRise=1000, caretSlopeRun=round(1000*SK) if it else 0)
    fb.setupNameTable(names, mac=False)
    fb.setupOS2(version=4, sTypoAscender=A, sTypoDescender=D, sTypoLineGap=0, usWinAscent=1060*S, usWinDescent=320*S, sxHeight=round(m['xh']*S), sCapHeight=CH*S, usWeightClass=400, usWidthClass=5, fsType=0, ulCodePageRange1=0x20000093, ulCodePageRange2=0, achVendID='TNTU',
                fsSelection=(0x80 | (0x01 if it else 0x40)), yStrikeoutPosition=round(m['xh']*.53*S), yStrikeoutSize=round(m['H']*S), ySubscriptXSize=1200, ySubscriptYSize=1200, ySubscriptYOffset=230, ySuperscriptXSize=1200, ySuperscriptYSize=1200, ySuperscriptYOffset=630)
    fb.font['OS/2'].panose.bFamilyType = 2; fb.font['OS/2'].panose.bSerifStyle = 11; fb.font['OS/2'].panose.bProportion = 9 if fam == 'mono' else 0
    fb.setupPost(italicAngle=-9.4 if it else 0, underlinePosition=-110*S, underlineThickness=round(m['H']*S), isFixedPitch=int(fam == 'mono')); fb.font['head'].macStyle = 2 if it else 0
    fb.font['head'].fontRevision = float(VERSION)
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x0F}; fb.font['gasp'] = gasp
    prep = newTable('prep'); prep.program = Program(); prep.program.fromBytecode(b'\xb8\x01\xff\x85\xb0\x04\x8d'); fb.font['prep'] = prep; fb.font['maxp'].maxStackElements = 4
    addOpenTypeFeaturesFromString(fb.font, features(m, fam)); return fb.font


FAMILY = dict(roman=('Tantau', 'Regular', 'Tantau'), italic=('Tantau', 'Italic', 'Tantau-Italic'), rounded=('Tantau Rounded', 'Regular', 'Tantau-Rounded'), mono=('Tantau Mono', 'Regular', 'Tantau-Mono'))


def instances(ds, family, ps, suffix, width, size):
    """the 36 named styles"""
    for wn, wv in (WIDTHS if width else [('', 100)]):
        for gn, gv in WEIGHTS:
            i = InstanceDescriptor(); full = (wn + ' ' + gn).strip() + suffix; full = 'Italic' if full == 'Regular Italic' else full
            i.styleName = full; i.familyName = family; i.postScriptFontName = f"{ps}-{full.replace(' ', '')}"
            i.location = {'Weight': ds.axes[0].map_forward(gv)}
            if width: i.location['Width'] = wv
            if size: i.location['Optical Size'] = 28
            ds.addInstance(i)


def stretch(vf):
    """offer the whole range of optical sizes; outside 17 to 28 nothing changes any more"""
    a = next(x for x in vf['fvar'].axes if x.axisTag == 'opsz'); lo = (a.minValue - a.defaultValue)/(a.defaultValue - OPSZ[0])
    a.minValue, a.defaultValue, a.maxValue = OPSZ; vf['avar'].segments['opsz'] = {-1.0: -1.0, lo: -1.0, 0.0: 0.0, 1.0: 1.0}


def stat(vf, fam, width, size):
    vals = [dict(value=v, name=n, **({'flags': 2, 'linkedValue': 700} if v == 400 else {})) for n, v in WEIGHTS]
    ax = [dict(tag='wght', name='Weight', ordering=1, values=vals)]
    if width: ax.append(dict(tag='wdth', name='Width', ordering=0, values=[dict(value=v, name=n or 'Normal', **({'flags': 2} if v == 100 else {})) for n, v in WIDTHS]))
    if size: ax.append(dict(tag='opsz', name='Optical Size', ordering=2, values=[dict(value=17, name='Text'), dict(value=28, name='Large', flags=2)]))
    if fam in ('roman', 'italic'): ax.append(dict(tag='ital', name='Italic', ordering=3, values=[dict(value=1, name='Italic')] if fam == 'italic' else [dict(value=0, name='Roman', flags=2, linkedValue=1)]))
    buildStatTable(vf, ax, elidedFallbackName=2, macNames=False)


def save(vf, file, masters):
    for n, g in vf['glyf'].glyphs.items():
        g.expand(vf['glyf'])
        if g.isComposite(): g.components[0].flags |= 0x0400
        elif g.numberOfContours > 1: g.flags[0] |= 0x40
    os.makedirs(f'{ROOT}/fonts/variable', exist_ok=True); os.makedirs(f'{ROOT}/fonts/webfonts', exist_ok=True)
    tags = [a.axisTag for a in vf['fvar'].axes]; out = f"{ROOT}/fonts/variable/{file}[{','.join(sorted(tags))}].ttf"; vf.save(out)
    w = TTFont(out); w.flavor = 'woff2'; w.save(f'{ROOT}/fonts/webfonts/{file}.woff2')
    return f"{file}: {len(vf.getGlyphOrder())} glyphs, {len(vf.getBestCmap())} characters, {masters} masters, ttf {os.path.getsize(out)//1024} KB, woff2 {os.path.getsize(f'{ROOT}/fonts/webfonts/{file}.woff2')//1024} KB"



def build(fam, pool):
    family, style, file = FAMILY[fam]; widths = [100] if fam == 'mono' else WD; ops = OP if fam in ('roman', 'italic') else [28]
    locs = [(w, d, o) for w in WG for d in widths for o in ops]
    ms = list(pool.map(draw_master, [(fam, *l) for l in locs])); qs = quadratics(ms); ps = file.replace('-', '')
    names = dict(familyName=family, styleName=style, uniqueFontIdentifier=f'{VERSION};TNTU;{file}', fullName=f'{family} {style}' if style != 'Regular' else family, version=f'Version {VERSION}', psName=f'{ps}-{style}' if fam != 'italic' else 'Tantau-Italic',
                 copyright='Copyright 2026 Julius Pätzke', licenseDescription='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org', licenseInfoURL='https://openfontlicense.org', designer='Tantau', description='A neo-grotesque with continuous weight, width and optical size.')
    ds = DesignSpaceDocument()
    def axis(tag, name, a, b, c, mp=None):
        x = AxisDescriptor(); x.tag, x.name, x.minimum, x.default, x.maximum = tag, name, a, b, c; x.map = mp or []; ds.addAxis(x)
    # light weights grow in even optical steps instead of even units
    axis('wght', 'Weight', 100, 400, 900, [(100, 100), (200, 172), (300, 276), (400, 400), (900, 900)])
    if len(widths) > 1: axis('wdth', 'Width', 62.5, 100, 125)
    if len(ops) > 1: axis('opsz', 'Optical Size', 17, 28, 28)
    for l, m, q in zip(locs, ms, qs):
        s = SourceDescriptor(); s.font = ttf(m, q, fam, names); s.name = str(l); s.location = {'Weight': l[0]}
        if len(widths) > 1: s.location['Width'] = l[1]
        if len(ops) > 1: s.location['Optical Size'] = l[2]
        ds.addSource(s)
    instances(ds, family, ps.replace('Italic', ''), ' Italic' if fam == 'italic' else '', len(widths) > 1, len(ops) > 1)
    vf, _, _ = varLib.build(ds)
    if len(ops) > 1: stretch(vf)
    stat(vf, fam, len(widths) > 1, len(ops) > 1)
    vf['name'].setName(ps, 25, 3, 1, 0x409)
    return save(vf, file, len(locs))


if __name__ == '__main__':
    fams = sys.argv[1:] or ['roman', 'italic', 'rounded', 'mono']
    if len(fams) > 1:
        import subprocess
        ps = [subprocess.Popen([sys.executable, __file__, f]) for f in fams]; sys.exit(max(q.wait() for q in ps))
    with ProcessPoolExecutor(2) as pool: print(build(fams[0], pool))
