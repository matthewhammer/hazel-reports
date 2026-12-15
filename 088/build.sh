#!/bin/sh
# ^report(88): caching earlier work in live programs, demand-driven stable sorting (WIP)
set -e; cd "$(dirname "$0")/.."; P=088/index.html
python3 088/gen088.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 088
python3 tools/theme_variants.py 088/img/thumb.svg
