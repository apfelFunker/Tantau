"""Technical checks on the built fonts.   python check.py [Tantau|Tantau-Italic|Tantau-Display|Tantau-Display-Italic|Tantau-Rounded|Tantau-Mono]"""
import glob, os, sys, itertools
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from build import ROOT, WEIGHTS
bad = []; ok = lambda c, m: None if c else bad.append(m)
def shape(font, t, fe={}):
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font, b, fe); return [(font.glyph_to_string(i.codepoint), p.x_advance, p.x_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
LANG = {'de': 'äöüßÄÖÜẞ', 'fr': 'àâæçéèêëîïôœùûüÿÀÂÆÇÉÈÊËÎÏÔŒÙÛÜŸ', 'es': 'áéíóúñü¿¡ÁÉÍÓÚÑÜ', 'pl': 'ąćęłńóśźżĄĆĘŁŃÓŚŹŻ', 'cs': 'áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ', 'tr': 'çğıiöşüÇĞIİÖŞÜ', 'ro': 'ăâîșțĂÂÎȘȚ', 'hu': 'őűŐŰ', 'is': 'ðþæöÐÞÆÖ', 'lv': 'āčēģīķļņšūžĀČĒĢĪĶĻŅŠŪŽ', 'lt': 'ąčęėįšųūžĄČĘĖĮŠŲŪŽ', 'da': 'æøåÆØÅ'}
for f in [x for x in sorted(glob.glob(ROOT + '/fonts/variable/*.ttf')) if len(sys.argv) < 2 or os.path.basename(x).startswith(sys.argv[1] + '[')]:
    n = os.path.basename(f); t = TTFont(f); cm = t.getBestCmap(); mono = 'Mono' in n
    for l, s in LANG.items(): ok(all(ord(c) in cm for c in s), f'{n}: {l} incomplete')
    F = hb.Font(hb.Face(open(f, 'rb').read())); axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in t['fvar'].axes}
    for loc in itertools.product(*axes.values()):
        F.set_variations(dict(zip(axes, loc))); w = f'{n} {loc}'
        if mono: ok({a for _, a, _ in shape(F, 'iMW@.%½→')} == {1200}, w + ' mono width')
        else:
            ok(len({a for _, a, _ in shape(F, '0123456789', {'tnum': True})}) == 1, w + ' tnum'); s = shape(F, 'AV'); k = s[0][1] - F.get_glyph_h_advance(t.getGlyphID('A')); ok(k < 0, f'{w} AV kern {k}')
        r = inst(TTFont(f), dict(zip(axes, loc))); g = r['glyf']
        for q in r.getGlyphOrder():
            x = g[q]
            if x.numberOfContours: ok(x.yMax <= r['OS/2'].usWinAscent and x.yMin >= -r['OS/2'].usWinDescent - 20, f'{w} {q} clipped {x.yMin} {x.yMax}')
            if q in r['hmtx'].metrics and r['hmtx'][q][0] < 0: bad.append(f'{w} {q} negative advance')
    F.set_variations({}); nm = lambda s, fe={}: [a for a, _, _ in shape(F, s, fe)]
    ok(nm('A1 12/34', {'frac': True}) == ['A', 'one', 'space', 'one.numr', 'two.numr', 'fraction', 'three.dnom', 'four.dnom'], n + ' frac'); ok(nm('(', {'case': True}) == ['parenleft.case'], n + ' case'); ok(nm('a', {'ss01': True}) == ['a.ss01'], n + ' ss01')
    ok(nm('i\u0301\u0302')[0] in ('uni00ED', 'dotlessi'), n + ' ccmp'); ok(shape(F, 'x\u0301')[1][2] != 0, n + ' mark')
    print(n, 'instances', len(t['fvar'].instances), 'glyphs', len(t.getGlyphOrder()))
ax = {}
for f in glob.glob(ROOT + '/fonts/variable/*opsz*.ttf'): ax[os.path.basename(f)] = [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in TTFont(f, lazy=True)['fvar'].axes]
ok(len(ax) == 4 and len(set(map(str, ax.values()))) == 1, f'Tantau and Tantau Display differ in their axes {ax}')
st = glob.glob(ROOT + '/fonts/static/*/*.ttf'); ps = [TTFont(f, lazy=True)['name'].getDebugName(6) for f in st]; ok(len(set(ps)) == len(st), 'duplicate static names'); print(len(st), 'static')
print('\n'.join(bad[:40]) or 'all checks passed'); sys.exit(bool(bad))
