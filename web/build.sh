#!/bin/sh
# Builds index.html from its parts: page shell, detector, page logic
cd "$(dirname "$0")"
{ cat head.html; sed '/module.exports/d' detect.js; cat tail.js; echo '</script></body></html>'; } > index.html
