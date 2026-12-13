#!/usr/bin/env python3
"""Report 97's size table: each member's core semantics (its engine, and its history types and export), counted without
comments or blank lines. Rust: // and /* */ (doc comments too); OCaml: (* *), nested; Lean: -- and /- -/, nested.
Strings are left alone (a comment marker inside a string literal would be miscounted; none of these files has one that
matters). Writes data/core-size.json."""
import json, os, re, sys

def strip_nested(s, open_, close):
    out, depth, i = [], 0, 0
    while i < len(s):
        if s.startswith(open_, i): depth += 1; i += len(open_); continue
        if depth and s.startswith(close, i): depth -= 1; i += len(close); continue
        if not depth: out.append(s[i])
        elif s[i] == "\n": out.append("\n")
        i += 1
    return "".join(out)

def strip(text, lang):
    if lang == "rust":
        text = strip_nested(text, "/*", "*/")
        text = re.sub(r"//[^\n]*", "", text)
    elif lang == "ocaml":
        text = strip_nested(text, "(*", "*)")
    elif lang == "lean":
        text = strip_nested(text, "/-", "-/")
        text = re.sub(r"--[^\n]*", "", text)
    return text

def count(paths, lang):
    lines = chars = 0
    for p in paths:
        t = strip(open(p).read(), lang)
        for l in t.splitlines():
            if l.strip(): lines += 1; chars += len(re.sub(r"\s", "", l))
    return lines, chars

# (each at the commit adapton-consensus pins, extracted with git show into the directory given)
S = sys.argv[1]
PINS = dict(l.split() for l in open(f"{S}/pins.txt"))
SYSTEMS = [
    ("Fumola", "rust", [f"{S}/fumola/mod.rs", f"{S}/fumola/state.rs", f"{S}/fumola/graphical/mod.rs"], [f"{S}/fumola/peek_value.rs"]),
    ("adapton-rs", "rust", [f"{S}/rs/lib.rs"], [f"{S}/rs/history.rs"]),
    ("adapton-ml", "ocaml", [f"{S}/ml/engine.ml"], [f"{S}/ml/history.ml"]),
    ("adapton-lean", "lean", [f"{S}/lean/Engine.lean"], [f"{S}/lean/History.lean", f"{S}/lean/Deriv.lean"]),
]
REPO = {"Fumola": "fumola", "adapton-rs": "adapton-rs", "adapton-ml": "adapton-ml", "adapton-lean": "adapton-lean"}
H = S
out = []
for name, lang, eng, hist in SYSTEMS:
    el, ec = count(eng, lang); hl, hc = count(hist, lang)
    raw = sum(len(open(p).read().splitlines()) for p in eng + hist)
    out.append({"system": name, "language": lang, "commit": PINS[REPO[name]][:10], "engine_files": [os.path.relpath(p, H) for p in eng], "history_files": [os.path.relpath(p, H) for p in hist],
                "engine_lines": el, "engine_chars": ec, "history_lines": hl, "history_chars": hc, "raw_lines": raw})
    print(f"{name:13} engine {el:5} lines {ec:6} chars | history {hl:4} lines {hc:6} chars | raw {raw}")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "core-size.json"), "w"), indent=1)
