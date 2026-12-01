#!/usr/bin/env python3
"""The series cards' blurbs, each at most LIMIT words (Matthew, 2026-12-01: "let's enforce a word limit on the blurbs").

  python3 tools/blurbs.py check                 every blurb in blurbs.json at most LIMIT words, else exit 1
  python3 tools/blurbs.py apply INDEX.html      write each card's <p class="blurb"> from blurbs.json, after the check;
                                                a card with no blurb here, or one over LIMIT words, stops it

blurbs.json, at the repo's top, maps a report's number ("075") to its card's blurb, as HTML: the one place a card's blurb
is written. A report's build (tools/report_data.py) takes its meta blurb from here too, and stops if it is over LIMIT
words, so a long one cannot be published. A report's own page may still describe itself at more length (its
<meta name="description">); the card is the short version.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, "blurbs.json")
LIMIT = 50


def text(h):
    """A blurb's words as a reader sees them: its markup taken out."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip()


def words(h):
    return len(text(h).split())


def load():
    return json.load(open(FILE, encoding="utf-8"))


def over(blurbs):
    return sorted((n, words(b)) for n, b in blurbs.items() if words(b) > LIMIT)


def get(nnn):
    """The card's blurb for report nnn, as plain text, or None; over LIMIT words, an error."""
    b = load().get(nnn)
    if b is None:
        return None
    if words(b) > LIMIT:
        raise SystemExit(f"blurbs.json: report {nnn}'s blurb is {words(b)} words; at most {LIMIT}")
    return text(b)


def check():
    bad = over(load())
    for n, w in bad:
        print(f"report {n}: {w} words; at most {LIMIT}")
    return not bad


def apply(index_path):
    if not check():
        raise SystemExit(1)
    blurbs = load()
    s = open(index_path, encoding="utf-8").read()
    missing = []

    def card(m):
        n = m.group(1)
        if n not in blurbs:
            missing.append(n)
            return m.group(0)
        return m.group(0)[: m.start(2) - m.start(0)] + blurbs[n] + m.group(0)[m.end(2) - m.start(0):]

    s2 = re.sub(r'<a class="thumb" href="(\d{3})/">.*?<p class="blurb">(.*?)</p>', card, s, flags=re.S)
    if missing:
        raise SystemExit("cards with no blurb in blurbs.json: " + ", ".join(missing))
    open(index_path, "w", encoding="utf-8").write(s2)
    print(f"{len(blurbs)} blurbs applied, each at most {LIMIT} words")


if __name__ == "__main__":
    if sys.argv[1:2] == ["check"]:
        sys.exit(0 if check() else 1)
    elif sys.argv[1:2] == ["apply"] and len(sys.argv) == 3:
        apply(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(2)
