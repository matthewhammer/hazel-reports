#!/bin/sh
# ^report(101), the agenda for 2026-12-16: its page from data/agenda.json (python3 tools/publish_agenda.py 101 "what changed").
set -e; cd "$(dirname "$0")/.."; P=101/index.html
python3 101/drivers/gen101.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
python3 tools/theme_variants.py 101/img/thumb.svg

