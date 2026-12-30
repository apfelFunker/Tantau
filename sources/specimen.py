"""Writes the one-file specimen with embedded fonts."""
import base64, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(R + '/sources/specimen.html').read()
s = re.sub(r'url\((fonts/webfonts/[^)]+)\)', lambda m: 'url(data:font/woff2;base64,' + base64.b64encode(open(f'{R}/{m[1]}', 'rb').read()).decode() + ')', s)
open(R + '/Tantau Schriftprobe.html', 'w').write(s); print(len(s)//1024, 'KB')
