#!/bin/sh
# ^report(102): the modular editors' incremental statics (#2469, #2939) beside adapton-ml over the same type checking code (WIP)
set -e; cd "$(dirname "$0")/.."; P=102/index.html
python3 102/gen102.py
python3 tools/report_refs.py $P; python3 tools/add_theme.py $P; python3 tools/add_listen.py $P; python3 tools/add_anchors.py $P; python3 tools/add_steps.py $P; python3 tools/add_syntax.py $P; python3 tools/add_table_blocks.py $P; python3 tools/add_highlights.py $P; python3 tools/report_data.py 102
sed -i 's|https://github.com/matthewhammer/hazel-performance-analysis/tree/main/102/data|data/meta.json|g;s|The same, with any raw files that survive, is in|The <a href="data/tables.json">tables</a> are available separately, with measurements in|g;s|<code>102/data/</code>|<code>data/meta.json</code>|g' "$P"
python3 tools/theme_variants.py 102/img/thumb.svg
