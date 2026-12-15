#!/bin/sh
# ^report(90): foreign nodes after the 12-11 meeting
set -e; cd "$(dirname "$0")/.."; P=090/index.html
python3 090/gen090.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 090
python3 tools/theme_variants.py 090/img/thumb.svg
