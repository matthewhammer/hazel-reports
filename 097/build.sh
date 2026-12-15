#!/bin/sh
# ^report(97): adapton-lean, Adapton's graphical semantics in Lean, the fourth member of adapton-consensus (WIP)
set -e; cd "$(dirname "$0")/.."; P=097/index.html
python3 097/gen097.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 097
python3 tools/thumb_art.py 097; python3 tools/theme_variants.py 097/img/thumb.svg
