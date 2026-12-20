"""Build the interactive Three.js viewer of the GrainTrust prototype.
Writes ../GrainTrust_3D_showcase.html (local copy) and ../site/index.html (the public GitHub Pages site, same content).
Screens are embedded as WebP data URIs and three.js r187 (vendor/, MIT licence) is inlined,
so the page is one self-contained file that works offline and from file://.
Run: python3 build_showcase.py"""
import base64, io, os, json, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, '..', 'screens', 'png')
SCREENS = [('01_home.png', 'New sample'), ('02_capture.png', 'Guided capture'), ('03_analysing.png', 'Analysing'),
           ('04_result.png', 'Result'), ('05_grainmap.png', 'Grain map'), ('06_refer.png', 'Refer to lab'),
           ('07_evidence.png', 'Evidence log'), ('08_model.png', 'Model and device')]
# the five records on the chain in step 6: same record numbers and (illustrative) hashes as screens/07_evidence.html
import hashlib
_h = lambda n: hashlib.sha256(('graintrust-demo-%d' % n).encode()).hexdigest()[:8]
RECORDS = [dict(no=n, kind=k, hash=_h(n)) for n, k in [(1202, 'Model'), (1203, 'Plan'), (1282, 'Photo'), (1283, 'Photo'), (1284, 'Result')]]
MARKER = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(HERE, '..', 'blender', 'marker.png'), 'rb').read()).decode()
# clickable prototype: hotspots measured from the screens' own HTML (screens/hotspots.sh), the grains of tray 1 with the
# same predicted labels as the grain-map screen, the grain-map render without a selected grain, and the tray photo for grain crops
import re
def _uri(im, q):
    buf = io.BytesIO(); im.save(buf, 'WEBP', quality=q, method=6); return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
_g = open(os.path.join(HERE, '..', 'screens', 'grains.js')).read()
TRAY = dict(w=int(re.search(r'W:(\d+)', _g).group(1)), h=int(re.search(r'H:(\d+)', _g).group(1)), sel=int(re.search(r'sel:(\d+)', _g).group(1)),
            ppc=json.load(open(os.path.join(HERE, '..', 'renders', 'tray_grains.json')))['px_per_cm'], grains=json.loads(re.search(r'grains:(\[.*\])\s*\}', _g, re.S).group(1)))
HOT = json.load(open(os.path.join(HERE, '..', 'screens', 'hotspots.json'))); CARD = HOT.pop('card')
BARE = _uri(Image.open(os.path.join(PNG, '05_grainmap_bare.png')).convert('RGB'), 92)
TRAYIMG = _uri(Image.open(os.path.join(HERE, '..', 'renders', 'tray.png')).convert('RGB').resize((1050, 1400), Image.LANCZOS), 82)
items = []
for fn, label in SCREENS:
    p = os.path.join(PNG, fn)
    if not os.path.exists(p):
        print('missing', fn); continue
    im = Image.open(p).convert('RGB')
    buf = io.BytesIO(); im.save(buf, 'WEBP', quality=92, method=6)
    items.append(dict(key=fn[:-4], label=label, src='data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()))
html = open(os.path.join(HERE, 'template.html')).read().replace('__SCREENS_JSON__', json.dumps(dict(screens=items, marker=MARKER, records=RECORDS, tray=TRAY, hotspots=HOT, card=CARD, bare=BARE, trayimg=TRAYIMG)).replace('</', '<\\/'))
V = os.path.join(HERE, 'vendor')
def block(i, f):
    s = open(os.path.join(V, f)).read().replace('</script', '<\\/script')
    return '<script type="text/plain" id="%s">\n%s\n</script>' % (i, s)
html = html.replace('<!--__VENDOR__-->', '\n'.join(block(i, f) for i, f in [('src-core', 'three.core.js'), ('src-three', 'three.module.js'),
    ('src-orbit', 'OrbitControls.js'), ('src-room', 'RoomEnvironment.js'), ('src-rbox', 'RoundedBoxGeometry.js')]))
SITE = os.path.join(HERE, '..', 'site')
os.makedirs(SITE, exist_ok=True)
for out in (os.path.join(HERE, '..', 'GrainTrust_3D_showcase.html'), os.path.join(SITE, 'index.html')):
    open(out, 'w').write(html)
shutil.copyfile(os.path.join(V, 'LICENSE'), os.path.join(SITE, 'THREE_LICENSE.txt'))
open(os.path.join(SITE, '.nojekyll'), 'w').close()
print('hotspots per screen:', {k: len(v) for k, v in HOT.items()}, 'total', sum(len(v) for v in HOT.values()))
print('screens embedded:', len(items), ' size MB:', round(os.path.getsize(os.path.join(SITE, 'index.html')) / 1e6, 2))
