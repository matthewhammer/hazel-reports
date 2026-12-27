#!/bin/sh
# ^report(105): the livelits MVP PR stack, December 2026, from 105/data/stack.py (republish: python3 tools/publish_agenda.py 105 "what changed").
set -e; cd "$(dirname "$0")/.."; P=105/index.html
python3 105/drivers/gen105.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
python3 tools/theme_variants.py 105/img/thumb.svg
