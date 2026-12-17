#!/bin/sh
# Builds app.html (phone app page) and copies it into the Android app's assets
cd "$(dirname "$0")"
{ cat app_head.html; sed '/module.exports/d' detect.js; cat app.js; echo '</script></body></html>'; } > app.html
mkdir -p ../android/app/src/main/assets && cp app.html ../android/app/src/main/assets/index.html
mkdir -p ../docs && cp app.html ../docs/index.html && cp index.html ../docs/demo.html
