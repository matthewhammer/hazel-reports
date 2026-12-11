"""^report(89)'s figures: borrowed from this week's reports as published (Matthew, 2026-12-11: "pull in figures from earlier
reports over the week"), each lifted from the report's page by its number, its relative links pointed back at that report,
and captioned with where it came from; and Gnome world's 🌰 table from the dashboard, as it is there."""
import os, re
SITE = os.path.expanduser("~/matthewhammer.github.io/hazel")

def _page(nnn):
    return open(os.path.join(SITE, "reports", nnn, "index.html"), encoding="utf-8").read()

def borrow(nnn, num):
    """Figure `num` (1-based) of report nnn: (svg-or-img html, caption, wide)"""
    s = _page(nnn)
    figs = re.findall(r"<figure[^>]*>(.*?)</figure>", s, re.S)
    body = figs[num - 1]
    cap = re.search(r"<figcaption>(.*?)</figcaption>", body, re.S)
    inner = re.sub(r"<figcaption>.*?</figcaption>", "", body, flags=re.S)
    inner = re.sub(r'(src|href)="(?!https?:|#|\.\./|/|data:)([^"]+)"', lambda m: f'{m.group(1)}="../{nnn}/{m.group(2)}"', inner)
    inner = re.sub(r'\bid="[^"]*"', "", inner)   # (ids are the source page's; two figures may share one here)
    c = re.sub(r"<[^>]+>", "", cap.group(1)).strip() if cap else ""
    c = re.sub(r"^Figure \d+\.\s*", "", c)
    if len(c) > 360: c = c[:360].rsplit(" ", 1)[0] + " …"
    link = f'From <a href="../{nnn}/">^report({int(nnn)})</a>, Figure {num}: '
    return (f'<div class="borrowed">{inner}</div>', link + c, True)

def dashboard_share():
    s = open(os.path.join(SITE, "dashboard", "index.html"), encoding="utf-8").read()
    i = s.index('<h2 id="hazel-share">'); j = s.index("<h2", i + 10)
    sec = s[i:j]
    sec = re.sub(r"<h2[^>]*>.*?</h2>", "", sec, count=1, flags=re.S)
    css = "\n".join(m for m in re.findall(r"[^{}]*\.share[^{}]*\{[^}]*\}", s))
    return sec, css

def css_from(nnn):
    """the source report's style element(s), so a borrowed figure keeps its classes and colours"""
    return "\n".join(re.findall(r"<style>(.*?)</style>", _page(nnn), re.S))

SHARE, SHARE_CSS = dashboard_share()

FIGS = {
    "jit-features": [borrow("083", 2), borrow("082", 1)],
    "jit-cells": [borrow("084", 1)],
    "jit-aside": [borrow("086", 2)],
    "games": [borrow("086", 1), borrow("086", 3)],
    "coll-maintain": [borrow("085", 3), borrow("087", 1)],
    "coll-cross": [borrow("088", 1)],
    "coll-index": [borrow("086", 4), borrow("086", 5)],
}
SOURCES = ["082", "083", "084", "085", "086", "087", "088"]
