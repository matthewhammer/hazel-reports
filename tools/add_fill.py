#!/usr/bin/env python3
"""A report's column fills the room between the nav bar and the window's edge (Matthew, 2026-12-01, of a report with its margins
marked: "similar margin issue for reports --- we fixed this on the main matthewhammer.org page. Let's reflect those changes to
subpages for reports next."). The homepage is sized in rem and its root font follows the room; a report is sized in px (its
text, figures and tables), so here the whole column is zoomed instead (CSS zoom on main), by the room over the column's own
width, never below 1: everything in it, px and all, grows together. The room is the window less the nav bar (its width, or the
folded button's), less a gutter; recomputed when the window resizes and when the bar is dragged or folded.

  python3 tools/add_fill.py page.html ...     idempotent, between markers; add_theme.py calls it on every page it themes"""
import re, sys

B, E = "<!-- fill: begin (tools/add_fill.py) -->", "<!-- fill: end -->"
BLOCK = B + """
<style id="fill-css">@media (min-width: 48rem) { main { zoom: var(--fill-zoom, 1); } }</style>
<script id="fill-js">(function () {
  var root = document.documentElement, main = document.querySelector("main"); if (!main) return;
  var cs0 = getComputedStyle(main), base = parseFloat(cs0.maxWidth) + parseFloat(cs0.paddingLeft) + parseFloat(cs0.paddingRight);   // read once, unzoomed
  function fit() {
    if (!matchMedia("(min-width: 48rem)").matches) { root.style.removeProperty("--fill-zoom"); return; }
    var nav = document.getElementById("cnav"), w = nav ? nav.getBoundingClientRect().width : 0;   // (fixed: no offsetParent)
    var bar = root.classList.contains("cnav-on") && w > 0 ? w : (root.classList.contains("cnav-off") ? 45 : 0);
    if (!(base > 0)) return;
    var room = root.clientWidth - bar - 24, z = String(Math.round(Math.max(1, Math.min(2.2, room / base)) * 1000) / 1000);
    if (root.style.getPropertyValue("--fill-zoom") !== z) root.style.setProperty("--fill-zoom", z);   // (unchanged: no write, so the observer settles)
  }
  fit(); addEventListener("resize", fit); addEventListener("load", fit);
  new MutationObserver(fit).observe(root, { attributes: true, attributeFilter: ["class", "style"] });
})();</script>
""" + E

def apply(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(re.escape(B) + r".*?" + re.escape(E) + r"\n?", "", s, flags=re.S)
    i = s.rfind("</body>")
    if i < 0: return f"{path}: no </body>"
    s = s[:i] + BLOCK + "\n" + s[i:]
    open(path, "w", encoding="utf-8").write(s)
    return f"{path}: fill"

if __name__ == "__main__":
    for p in sys.argv[1:]: print(apply(p))
