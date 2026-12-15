#!/bin/sh
# ^report(76), Gnome World's Hazel, a Tour: the page from gen076.py (its data from the world-tour job, data/world-tour.json), then the series tools
set -e; cd "$(dirname "$0")/.."; P=076/index.html
python3 076/gen076.py
python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/report_refs.py $P; python3 tools/link_prs.py $P
python3 tools/add_steps.py $P; python3 tools/report_data.py 076; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
