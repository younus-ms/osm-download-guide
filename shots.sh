#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
mkdir -p screenshots
for lang in ar en; do for s in overview data series analyses sim sources method; do
  google-chrome --headless=new --disable-gpu --no-sandbox --hide-scrollbars --window-size=1280,1700 \
    --virtual-time-budget=5000 --screenshot="screenshots/$s-$lang.png" "file://$PWD/dist/index.html?lang=$lang&screen=$s" >/dev/null 2>&1
done; done
ls screenshots | wc -l
