#!/bin/sh
# ^report(80): the page from gen080.py (its data in data/)
set -e; cd "$(dirname "$0")/.."; P=080/index.html
python3 080/gen080.py
python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/report_refs.py $P; python3 tools/link_prs.py $P
python3 tools/add_steps.py $P; python3 tools/report_data.py 080; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
