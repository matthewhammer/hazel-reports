#!/bin/sh
# ^report(84): calling Hazel, the glue (final draft)
set -e; cd "$(dirname "$0")/.."; P=084/index.html
python3 084/gen084.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
python3 tools/theme_variants.py 084/img/thumb.svg
