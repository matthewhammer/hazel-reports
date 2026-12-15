#!/bin/sh
# ^report(86): livelits with indexes, database-style data beside the AST (WIP)
set -e; cd "$(dirname "$0")/.."; P=086/index.html
python3 086/gen086.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 086
python3 tools/theme_variants.py 086/img/thumb.svg
