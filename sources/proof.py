"""Proof sheets from the built fonts, shaped by HarfBuzz.
python proof.py out.png size 'font|axes|text|features' ...   font: roman italic rounded mono or a path"""
import sys, os, io, subprocess, glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/fonts/variable/'
F = dict(roman=R+'Tantau[opsz,wdth,wght].ttf', italic=R+'Tantau-Italic[opsz,wdth,wght].ttf', rounded=R+'Tantau-Rounded[wdth,wght].ttf', mono=R+'Tantau-Mono[wght].ttf')
def row(a, size):
    f, ax, t, *fe = a.split('|')
    c = ['hb-view', F.get(f, f), f'--text={t}', f'--font-size={size}', '--output-format=png', '--margin=6', '--output-file=-']
    if ax: c.append('--variations=' + ax)
    if fe: c.append('--features=' + fe[0])
    return Image.open(io.BytesIO(subprocess.run(c, capture_output=True, check=True).stdout)).convert('L')
if __name__ == '__main__':
    out, size = sys.argv[1], int(sys.argv[2])
    with ThreadPoolExecutor(8) as ex: ims = list(ex.map(lambda a: row(a, size), sys.argv[3:]))
    o = Image.new('L', (max(i.width for i in ims), sum(i.height for i in ims)), 255); y = 0
    for i in ims: o.paste(i, (0, y)); y += i.height
    o.save(out)
