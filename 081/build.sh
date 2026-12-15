#!/bin/sh
# ^report(81), the agenda for 2026-12-02: its page from data/agenda.json. Local only until Matthew publishes it (then: python3 tools/publish_agenda.py 66 "what changed").
set -e; cd "$(dirname "$0")/.."; P=081/index.html
python3 081/drivers/gen081.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
python3 tools/theme_variants.py 081/img/thumb.svg

