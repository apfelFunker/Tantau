"""Fixed styles cut from the variable fonts, overlaps removed.   python statics.py"""
import os, sys, warnings, logging
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from build import ROOT, WEIGHTS, WIDTHS, VERSION
logging.disable(logging.WARNING)
V = ROOT + '/fonts/variable/'
CSSW = {62.5: 2, 78: 3, 100: 5, 125: 7}


def jobs():
    out = []
    def add(file, family, loc, it, folder, wd=100):
        for n, w in WEIGHTS: out.append((file, family, n, w, {**loc, 'wght': w}, it, folder, wd))
    for it, f in ((0, 'Tantau[opsz,wdth,wght].ttf'), (1, 'Tantau-Italic[opsz,wdth,wght].ttf')):
        add(f, 'Tantau', dict(wdth=100, opsz=28), it, 'Tantau'); add(f.replace('Tantau', 'Tantau-Display', 1), 'Tantau Display', dict(wdth=100, opsz=28), it, 'Tantau Display'); add(f, 'Tantau Text', dict(wdth=100, opsz=17), it, 'Tantau Text')
        for wn, wv in WIDTHS:
            if wn: add(f, 'Tantau ' + wn, dict(wdth=wv, opsz=28), it, 'Tantau ' + wn, wv)
    add('Tantau-Rounded[wdth,wght].ttf', 'Tantau Rounded', dict(wdth=100), 0, 'Tantau Rounded'); add('Tantau-Mono[wght].ttf', 'Tantau Mono', {}, 0, 'Tantau Mono')
    return out


def cut(j):
    warnings.filterwarnings('ignore'); file, family, n, w, loc, it, folder, wd = j; f = TTFont(V + file)
    f = instancer.instantiateVariableFont(f, loc, inplace=True, overlap=instancer.OverlapMode.REMOVE)
    if 'STAT' in f: del f['STAT']
    style = (n + (' Italic' if it else '')).replace('Regular Italic', 'Italic'); ps = f"{family.replace(' ', '')}-{style.replace(' ', '')}"
    nm = f['name']; keep = {0, 5, 9, 10, 13, 14} | {r.nameID for r in nm.names if r.nameID > 255}; nm.names = [r for r in nm.names if r.nameID in keep]
    rib = {'Regular': 'Regular', 'Italic': 'Italic', 'Bold': 'Bold', 'Bold Italic': 'Bold Italic'}.get(style)
    put = lambda i, s: nm.setName(s, i, 3, 1, 0x409)
    put(1, family if rib else f'{family} {n}'); put(2, rib or ('Italic' if it else 'Regular')); put(3, f'{VERSION};TNTU;{ps}'); put(4, f'{family} {style}'); put(6, ps)
    if not rib: put(16, family); put(17, style)
    o = f['OS/2']; o.usWeightClass = w; o.usWidthClass = CSSW[wd]; b = rib in ('Bold', 'Bold Italic')
    o.fsSelection = 0x80 | (1 if it else 0) | (0x20 if b else 0) | (0x40 if rib == 'Regular' or (not rib and not it) else 0); f['head'].macStyle = (1 if b else 0) | (2 if it else 0)
    d = f'{ROOT}/fonts/static/{folder}'; os.makedirs(d, exist_ok=True); f.save(f'{d}/{ps}.ttf'); return ps


if __name__ == '__main__':
    with ProcessPoolExecutor(8) as p: print(len(list(p.map(cut, jobs()))), 'static fonts')
