#!/bin/sh
# ^report(104): #3248 again on adapton-ml 0.3.0 (WIP)
set -e; cd "$(dirname "$0")/.."; P=104/index.html
python3 104/gen104.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_steps.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 104
python3 tools/theme_variants.py 104/img/thumb.svg
