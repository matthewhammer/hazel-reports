#!/bin/sh
# ^report(92): varying demand for incremental sorting traces (WIP)
set -e; cd "$(dirname "$0")/.."; P=092/index.html
python3 092/gen092.py
python3 092/gen092_code.py; python3 tools/add_theme.py 092/code.html; python3 tools/add_syntax.py 092/code.html
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 092
python3 tools/theme_variants.py 092/img/thumb.svg
