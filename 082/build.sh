#!/bin/sh
# ^report(82): five Hazel features for the 100% campaign, a design (final draft)
set -e; cd "$(dirname "$0")/.."; P=082/index.html
python3 082/drivers/gen082.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
python3 tools/theme_variants.py 082/img/thumb.svg
