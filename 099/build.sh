#!/bin/sh
# ^report(99): Gnome World's load time in Hazel (WIP)
set -e; cd "$(dirname "$0")/.."; P=099/index.html
python3 099/gen099.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 099
python3 tools/thumb_art.py 099; python3 tools/theme_variants.py 099/img/thumb.svg
