#!/bin/sh
# ^report(94): report 92 for Rust, 50,000 to 1,000,000 elements (WIP)
set -e; cd "$(dirname "$0")/.."; P=094/index.html
python3 094/gen094.py
[ -f 094/code.html ] && python3 tools/add_theme.py 094/code.html && python3 tools/add_syntax.py 094/code.html
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 094
python3 tools/thumb_art.py 094   # the drawn thumbnail (the Adapton bonsai), over the generator's chart
python3 tools/theme_variants.py 094/img/thumb.svg
