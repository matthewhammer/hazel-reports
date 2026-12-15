#!/bin/sh
# ^report(96): adapton-ml (OCaml) against adapton-rs (Rust) (WIP)
set -e; cd "$(dirname "$0")/.."; P=096/index.html
python3 096/gen096.py
python3 tools/report_refs.py $P; python3 tools/link_prs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 096
python3 tools/thumb_art.py 096; python3 tools/theme_variants.py 096/img/thumb.svg
