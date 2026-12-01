#!/bin/sh
# ^report(74), the draft revision against Gnome world all in JavaScript (^ticket(916)): the page from body.html and gen074.py (its data from
# data/*.json), then the series tools in their order, building 074-draft/index.html (not 074/, which is the published report's)
set -e; cd "$(dirname "$0")/.."; P=074-draft/index.html
python3 074-draft/gen074.py
python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/report_refs.py $P; python3 tools/link_prs.py $P
python3 tools/add_steps.py $P; python3 -c 'import sys, builtins; sys.path.insert(0, "tools"); import report_data as r; r.int = lambda x, *a: 74 if x == "074-draft" else builtins.int(x, *a); r.main("074-draft")'; python3 tools/add_anchors.py $P; python3 tools/add_highlights.py $P
