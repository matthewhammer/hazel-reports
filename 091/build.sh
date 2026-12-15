#!/bin/sh
# ^report(91): why loading our games takes so long, sometimes
set -e; cd "$(dirname "$0")/.."; P=091/index.html
python3 091/gen091.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 091
