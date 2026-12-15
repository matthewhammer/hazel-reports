#!/usr/bin/env python3
"""One box around each table and its caption, so a screenshot picker (Firefox's "drag or click to select a region")
snaps to the whole table, caption included, for pasting into Slack (Matthew, 2026-12-15: "a div around each table to
make copy and paste easier into slack"). The caption is the <p class="tcap"> just before or just after the table.
The box has the page's own background and some padding, so the picture is not cut at the text's edge.
Run after the report's generator; running it twice changes nothing.
  python3 tools/add_table_blocks.py NNN/index.html"""
import re, sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
OPEN, CLOSE = '<div class="tblock">', '</div><!--/tblock-->'
# (undo an earlier run first)
s = re.sub(r'<div class="tblock">(.*?)</div><!--/tblock-->', r"\1", s, flags=re.S)
s = re.sub(r'<style id="tblock-css">.*?</style>', "", s, flags=re.S)

CAP = r'<p class="tcap"[^>]*>(?:(?!</p>).)*</p>'
# (a table in its scrolling wrap, or a bare one; a caption may sit just before or just after)
TAB = r'(?:<div class="wrap">\s*<table\b.*?</table>\s*</div>|(?<!<div class="wrap">)<table\b.*?</table>)'
# (a page puts its captions on one side; take that side's, so a table never takes the next table's caption)
before = len(re.findall(rf'{CAP}\s*{TAB}', s, re.S)) >= len(re.findall(rf'{TAB}\s*{CAP}', s, re.S))
pat = re.compile(rf'(?:{CAP}\s*)?{TAB}' if before else rf'{TAB}(?:\s*{CAP})?', re.S)
s, n = pat.subn(lambda m: OPEN + m.group(0) + CLOSE, s)
css = ('<style id="tblock-css">.tblock{background:var(--paper,var(--bg,Canvas));padding:10px 14px 12px;margin:1em -14px;'
       'border-radius:6px;display:flow-root}.tblock>.tcap{margin-top:0}.tblock>.wrap{margin-bottom:0}</style>')
s = s.replace("</head>", css + "</head>", 1)
open(p, "w", encoding="utf-8").write(s)
print(f"{p}: {n} tables boxed")
