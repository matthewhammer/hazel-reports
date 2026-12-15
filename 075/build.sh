#!/bin/sh
# ^report(75), the draft (^ticket(908)): the page from body.html, figs075.py and gen075.py (its data from data/*.json, staged from a
# sky-frames run by drivers/stage_run.py), then the series tools in their order, building 075/index.html; report_data's
# numeric-folder assumption adapted as 074-draft's build does (the folder is 075, the report 75)
set -e; cd "$(dirname "$0")/.."; P=075/index.html
python3 075/gen075.py > /dev/null
python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/report_refs.py $P; python3 tools/link_prs.py $P
python3 tools/add_steps.py $P; python3 -c 'import sys, builtins; sys.path.insert(0, "tools"); import report_data as r; r.int = lambda x, *a: 75 if x == "075" else builtins.int(x, *a); r.main("075")'; python3 tools/add_anchors.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P
