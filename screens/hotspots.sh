#!/bin/zsh
# Measures every control marked data-hs on the eight screens (getBoundingClientRect at 390x844, the render size)
# and writes hotspots.json; also renders the bare grain-map base used by the clickable prototype. Usage: ./hotspots.sh
cd "$(dirname "$0")"; D="$(pwd)"; C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
python3 - "$D" "$C" <<'PY'
import sys, subprocess, re, json, html
D, C = sys.argv[1], sys.argv[2]; out = {}
for n in ['01_home','02_capture','03_analysing','04_result','05_grainmap','06_refer','07_evidence','08_model']:
    dom = subprocess.run([C,'--headless=new','--disable-gpu','--hide-scrollbars','--window-size=390,844','--allow-file-access-from-files','--virtual-time-budget=3000','--dump-dom','file://%s/%s.html#hs'%(D,n)],capture_output=True,text=True).stdout
    m = re.search(r'data-hsjson="([^"]*)"', dom); out[n] = json.loads(html.unescape(m.group(1))); print(n, len(out[n]))
    c = json.loads(html.unescape(re.search(r'data-cardjson="([^"]*)"', dom).group(1)))
    if c: out['card'] = c
json.dump(out, open(D+'/hotspots.json','w'), ensure_ascii=False, indent=0)
PY
"$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=3 --window-size=390,844 --allow-file-access-from-files --virtual-time-budget=3000 --screenshot="$D/png/05_grainmap_bare.png" "file://$D/05_grainmap.html#bare" >/dev/null 2>&1
