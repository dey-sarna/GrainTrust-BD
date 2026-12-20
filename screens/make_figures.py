#!/usr/bin/env python3
"""Rebuild the two proposal figures from the current screen PNGs.

  01_Proposal/figures/app_screens.jpg      all eight screens, 2800x2860
  01_Proposal/figures/app_screens_key.jpg  screens 4, 5 and 6, 2010x1370

Run ./render.sh first so png/*.png are current, then: python3 make_figures.py
Needs Google Chrome and Pillow.
"""
import os, re, subprocess, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FIG = os.path.join(ROOT, '01_Proposal', 'figures')
RENDERS = os.path.join(os.path.dirname(HERE), 'renders')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


def shot(html_path, w, h, out_png):
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--force-device-scale-factor=2', '--window-size=%d,%d' % (w, h),
                    '--allow-file-access-from-files', '--virtual-time-budget=3000',
                    '--screenshot=' + out_png, 'file://' + html_path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def jpg(png, out, size):
    im = Image.open(png).convert('RGB')
    assert im.size == size, (png, im.size, size)
    im.save(out, quality=90)
    print(out, im.size)


# 1. all eight screens, from overview.html
grid_png = os.path.join(HERE, 'png', 'overview.png')
shot(os.path.join(HERE, 'overview.html'), 1400, 1430, grid_png)
Image.open(grid_png).save(os.path.join(RENDERS, 'app_screens.png'))
jpg(grid_png, os.path.join(FIG, 'app_screens.jpg'), (2800, 2860))

# 2. key screens 4, 5, 6: same phone frame and caption style as overview.html
src = open(os.path.join(HERE, 'overview.html')).read()
style = re.search(r'<style>.*?</style>', src, re.S).group(0)
figs = [f for f in re.findall(r'<figure>.*?</figure>', src, re.S)
        if re.search(r'png/0[456]_', f)]
assert len(figs) == 3
figs = [f.replace('src="png/', 'src="file://' + HERE + '/png/') for f in figs]
key_css = ('<style>body{width:1005px !important;padding:10px 17px 0 !important}'
           '.row{grid-template-columns:repeat(3,1fr) !important;gap:0 33px !important}</style>')
html = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">' + style + key_css +
        '</head><body><div class="row">' + ''.join(figs) + '</div></body></html>')
with tempfile.TemporaryDirectory() as tmp:
    page, png = os.path.join(tmp, 'key.html'), os.path.join(tmp, 'key.png')
    open(page, 'w').write(html)
    shot(page, 1005, 685, png)
    jpg(png, os.path.join(FIG, 'app_screens_key.jpg'), (2010, 1370))
