#!/usr/bin/env python3
"""Report 94's figures and tables for Adapton/adapton-rs's README (Matthew, 2026-12-12: "Put a summary of report 94 into
the README, especially the cross over plots, and the memory comparison"; "also give the code listings there too ... in the
README"). Writes standalone SVGs (light and dark by the viewer's scheme) to ~/adapton-rs/docs/report94 and the tables as
Markdown to stdout.   python3 094/readme094.py"""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser("~/adapton-rs/docs/report94")
s = open(os.path.join(HERE, "index.html")).read()
STYLE = """<style>
svg { --paper: #ffffff; --ink: #1f2328; --line: #e3e0d8; }
@media (prefers-color-scheme: dark) { svg { --paper: #0d1117; --ink: #e6edf3; --line: #30363d; } }
text { font: 12px system-ui, -apple-system, "Segoe UI", sans-serif; fill: var(--ink); }
.lbl { font-size: 12.5px; } .grid { stroke: var(--line); stroke-width: 1; } .axis, .tick { stroke: var(--ink); }
</style>"""
def fig(n):
    m = re.search(rf'<figure id="figure-{n}">(<svg.*?</svg>)<figcaption>(.*?)</figcaption>', s, re.S)
    svg, cap = m.group(1), html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg); w, h = vb.group(1), vb.group(2)
    svg = re.sub(r"^<svg[^>]*>", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{STYLE}<rect width="100%" height="100%" fill="var(--paper)"/>', svg)
    svg = re.sub(r'\sdata-[a-z]+="[^"]*"', "", svg)
    return svg, cap
def tab(n):
    m = re.search(rf'<p class="tcap" id="table-{n}">(.*?)</p><div class="wrap"><table>(.*?)</table>', s, re.S)
    rows = [[html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[hd]>(.*?)</t[hd]>", r, re.S)] for r in re.findall(r"<tr>(.*?)</tr>", m.group(2), re.S)]
    md = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])] + ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))), "\n".join(md)
os.makedirs(OUT, exist_ok=True)
titles = {}
for m in re.finditer(r'<figure id="figure-(\d+)"><svg[^>]*aria-label="([^"]*)"', s): titles[int(m.group(1))] = m.group(2)
for n, t in titles.items():
    if n == 1: continue
    svg, cap = fig(n)
    name = f"figure-{n}.svg"
    open(os.path.join(OUT, name), "w").write(svg)
    print(f"FIG {n}\t{name}\t{t}\t{cap[:200]}")
for m in re.finditer(r'<p class="tcap" id="table-(\d+)"><b>Table \d+\.</b> ([^<]{0,90})', s):
    print(f"TAB {m.group(1)}\t{html.unescape(m.group(2))}")
json.dump({n: tab(n) for n in (int(x) for x in re.findall(r'<p class="tcap" id="table-(\d+)"', s))}, open(os.path.join(HERE, "data", "readme-tables.json"), "w"), indent=1, ensure_ascii=False)
