#!/bin/sh
# ^report(100): the modular editors' incremental statics (#2469, #2939) beside adapton-ml over the same type checking code (WIP)
set -e; cd "$(dirname "$0")/.."; P=100/index.html
python3 100/gen100.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_steps.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 100
python3 tools/thumb_art.py 100; python3 tools/theme_variants.py 100/img/thumb.svg
