#!/bin/sh
# ^report(85): sequences after level trees, and sorting under edits (WIP)
set -e; cd "$(dirname "$0")/.."; P=085/index.html
python3 085/gen085.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 085
python3 tools/theme_variants.py 085/img/thumb.svg
