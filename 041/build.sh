#!/bin/sh
# ^report(41): the page from body.html and gen041.py, then the series tools in their order
set -e; cd "$(dirname "$0")/.."; P=041/index.html
python3 041/gen041.py
python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/report_refs.py $P; python3 tools/link_prs.py $P
python3 tools/add_steps.py $P; python3 tools/report_data.py 041; python3 tools/add_anchors.py $P; python3 tools/draft_cards.py

# (2026-12-01) closed: its last section, Since this report, and the mark closed
python3 tools/close_reports.py 41; python3 tools/add_anchors.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
