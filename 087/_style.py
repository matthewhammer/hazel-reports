EXTRA = """
  pre.code { overflow-x: auto; font-size: 0.82em; }
  .wrap { overflow-x: auto; max-width: 100%; }   /* (a wide table scrolls in its box, not the page, on a phone) */
  .viz { --s1: #2a78d6; --s2: #eb6834; --s3: #1baf7a; --s4: #eda100; --s5: #9b59d0; --s6: #d1457f; --s7: #6b7f2a; --s8: #5f6b7a; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .viz { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --s5: #a66ee0; --s6: #e0659a; --s7: #93a845; --s8: #8b97a6; } }
  :root[data-theme="dark"] .viz { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --s5: #a66ee0; --s6: #e0659a; --s7: #93a845; --s8: #8b97a6; }
  .viz .grid { stroke: var(--line); stroke-width: 1; }
  .viz text { fill: var(--muted); font-size: 11px; }
  .viz text.lbl { fill: var(--ink); }
  .viz { cursor: crosshair; }
  .tcap { margin: 1.2em 0 0.3em; font-size: 0.92em; }
  .main-idea { border-left: 4px solid var(--accent, #2563eb); padding: 0.4em 0 0.4em 0.9em; margin: 1.2em 0 0.6em; }
  ul.findings { margin-top: 0.3em; } ul.findings li { margin: 0.25em 0; }
  tr.edge td { color: var(--muted); font-style: italic; }
  .bubble { position: fixed; z-index: 50; pointer-events: none; background: var(--paper); color: var(--ink); border: 1px solid var(--line);
            border-radius: 6px; padding: 8px 12px; font: inherit; font-size: 1rem; line-height: 1.45; box-shadow: 0 2px 10px rgba(0,0,0,0.18); }
  .bubble .sw { display: inline-block; width: 0.75em; height: 0.75em; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
  .bubble .k { color: var(--muted); }
"""
# (Matthew, 2026-12-07: "for figure 8, and all future plots, I want to hover over the line and get the data in a bubble (labeled numbers,
# with vert and horz labels in the bubble along with the two numbers)"): the nearest point within 40 px of the pointer, in any chart
BUBBLE = """<script>(function () {
  var b = document.createElement("div"); b.className = "bubble"; b.hidden = true; document.body.appendChild(b);
  function near(svg, e) { var best = null, bd = 40 * 40;
    svg.querySelectorAll("circle[data-y]").forEach(function (c) { var r = c.getBoundingClientRect(), dx = r.left + r.width / 2 - e.clientX, dy = r.top + r.height / 2 - e.clientY, d = dx * dx + dy * dy;
      if (d < bd) { bd = d; best = c; } }); return best; }
  document.querySelectorAll("svg.viz").forEach(function (svg) {
    svg.addEventListener("mousemove", function (e) { var c = near(svg, e); if (!c) { b.hidden = true; return; }
      var d = c.dataset, cs = getComputedStyle(c).fill;
      b.innerHTML = '<div><span class="sw" style="background:' + cs + '"></span><b></b></div><div><span class="k"></span>: <span></span></div><div><span class="k"></span>: <span></span></div>';
      var f = b.querySelectorAll("b, span:not(.sw)"); f[0].textContent = d.s; f[1].textContent = d.xl; f[2].textContent = d.x; f[3].textContent = d.yl; f[4].textContent = d.y;
      b.hidden = false; var x = e.clientX + 14, y = e.clientY + 14, w = b.offsetWidth, h = b.offsetHeight;
      b.style.left = Math.min(x, innerWidth - w - 8) + "px"; b.style.top = (y + h > innerHeight ? e.clientY - h - 10 : y) + "px"; });
    svg.addEventListener("mouseleave", function () { b.hidden = true; });
  });
})();</script>"""

