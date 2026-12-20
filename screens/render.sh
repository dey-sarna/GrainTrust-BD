#!/bin/zsh
# Renders the eight screens to PNG (1170x2532) with headless Chrome. Usage: ./render.sh [name ...]
cd "$(dirname "$0")"; D="$(pwd)"; C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
names=("$@"); [ ${#names} -eq 0 ] && names=(01_home 02_capture 03_analysing 04_result 05_grainmap 06_refer 07_evidence 08_model)
for f in $names; do
  "$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=3 --window-size=390,844 \
    --allow-file-access-from-files --virtual-time-budget=3000 --screenshot="$D/png/$f.png" "file://$D/$f.html" >/dev/null 2>&1
  echo "$f: $(sips -g pixelWidth -g pixelHeight "$D/png/$f.png" | tail -2 | awk '{print $2}' | tr '\n' ' ')"
done
