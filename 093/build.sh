#!/bin/sh
# ^report(93): Fumola and Rust side by side (WIP)
set -e; cd "$(dirname "$0")/.."; P=093/index.html
python3 093/gen093.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 093
python3 tools/thumb_art.py 093   # the drawn thumbnail (the Adapton bonsai), over the generator's chart
python3 tools/theme_variants.py 093/img/thumb.svg
