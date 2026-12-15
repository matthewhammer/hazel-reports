#!/bin/sh
# ^report(98): Adapton in Hazel's core? dev's incremental evaluator and the Adapton standard (WIP)
set -e; cd "$(dirname "$0")/.."; P=098/index.html
python3 098/gen098.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_steps.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 098
python3 tools/thumb_art.py 098; python3 tools/theme_variants.py 098/img/thumb.svg
