#!/bin/sh
# ^report(83): porting JavaScript to Hazel for hazel-jit, a developer's guide (WIP)
set -e; cd "$(dirname "$0")/.."; P=083/index.html
python3 083/drivers/gen083.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
python3 tools/theme_variants.py 083/img/thumb.svg
