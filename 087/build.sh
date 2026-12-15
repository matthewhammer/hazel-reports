#!/bin/sh
# ^report(87): change propagation in Fumola, chunk sizes in milliseconds (WIP)
set -e; cd "$(dirname "$0")/.."; P=087/index.html
python3 087/gen087.py
python3 087/gen087_code.py; python3 tools/add_theme.py 087/code.html; python3 tools/add_syntax.py 087/code.html
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 087
python3 tools/theme_variants.py 087/img/thumb.svg
