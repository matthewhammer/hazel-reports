#!/bin/sh
# ^report(74): the page from body.html and gen074.py (its data from data/*.json, written as the trial's checks run), then the series tools in their order
set -e; cd "$(dirname "$0")/.."; P=074/index.html
python3 074/gen074.py
python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/report_refs.py $P; python3 tools/link_prs.py $P
python3 tools/add_steps.py $P; python3 tools/report_data.py 074; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/draft_cards.py
