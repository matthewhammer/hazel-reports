#!/bin/sh
# ^report(103), the agenda for 2026-12-16: its page from data/agenda.json (python3 tools/publish_agenda.py 103 "what changed").
set -e; cd "$(dirname "$0")/.."; P=103/index.html
python3 103/drivers/gen103.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
python3 tools/theme_variants.py 103/img/thumb.svg

