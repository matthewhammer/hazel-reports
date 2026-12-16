#!/usr/bin/env python3
"""Syntax highlighting for a report's code listings (Matthew, 2026-11-30: "please use syntax highlighting for code listings.
please just recall that as a global request, implicit everywhere"). Every <pre class="code ..."> of the page is coloured by its
tokens: keywords, types and constructors (a capital first), numbers, strings, comments, operators and well-known builtins, in
colours of the page's light and dark themes (:root[data-theme], else the system's). Its language is the block's data-lang
("hazel" or "js") or, without one, told by its marks: Hazel's # comments #, let ... in, fun, <-, :=, use Float in; JavaScript's
=>, const, function, ;, ===, // comments. Only the text between tags is coloured, so a listing's own <b> or <a> stays as it is.
Idempotent: its spans (class "sx sx-...") and its style (between markers) are taken out and made again.

  python3 tools/add_syntax.py NNN/index.html ..."""
import html, re, sys

B, E = "<!-- syntax: begin -->", "<!-- syntax: end -->"
STYLE = B + """<style>
:root { --sx-kw: #7c3aed; --sx-ty: #0e7490; --sx-num: #b45309; --sx-str: #15803d; --sx-com: #6b7280; --sx-op: #be185d; --sx-fn: #1d4ed8; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --sx-kw: #c4b5fd; --sx-ty: #67e8f9; --sx-num: #fbbf24; --sx-str: #86efac; --sx-com: #9ca3af; --sx-op: #f9a8d4; --sx-fn: #93c5fd; } }
:root[data-theme="dark"] { --sx-kw: #c4b5fd; --sx-ty: #67e8f9; --sx-num: #fbbf24; --sx-str: #86efac; --sx-com: #9ca3af; --sx-op: #f9a8d4; --sx-fn: #93c5fd; }
pre.code .sx-kw { color: var(--sx-kw); font-weight: 600; } pre.code .sx-ty { color: var(--sx-ty); } pre.code .sx-num { color: var(--sx-num); }
pre.code .sx-str { color: var(--sx-str); } pre.code .sx-com { color: var(--sx-com); font-style: italic; } pre.code .sx-op { color: var(--sx-op); }
pre.code .sx-fn { color: var(--sx-fn); }
code[data-lang] .sx-kw { color: var(--sx-kw); font-weight: 600; } code[data-lang] .sx-ty { color: var(--sx-ty); } code[data-lang] .sx-num { color: var(--sx-num); }
code[data-lang] .sx-str { color: var(--sx-str); } code[data-lang] .sx-com { color: var(--sx-com); font-style: italic; } code[data-lang] .sx-op { color: var(--sx-op); }
code[data-lang] .sx-fn { color: var(--sx-fn); }
svg text .sx-kw { fill: var(--sx-kw); font-weight: 600; } svg text .sx-ty { fill: var(--sx-ty); } svg text .sx-num { fill: var(--sx-num); } svg text .sx-str { fill: var(--sx-str); }
svg text .sx-com { fill: var(--sx-com); font-style: italic; } svg text .sx-op { fill: var(--sx-op); } svg text .sx-fn { fill: var(--sx-fn); }
</style>""" + E

HZ_KW = set("let in fun case end if then else type module test rec and or use".split())
HZ_FN = set(("each pure bind get set cell run_act run_in peek size floats32 bytes ints32 obj field fields nth length fold_left fold_right map filter "
             "reverse float_mod float_of_int int_of_float round floor ceil sin cos sqrt float_max float_min mod string_of_int").split())
JS_KW = set(("const let var function return if else for while do break continue new typeof instanceof in of switch case default this null undefined "
             "true false try catch finally throw class extends async await yield delete void").split())
JS_FN = set("Math Number String Array Object JSON console performance Float32Array Int32Array Uint8Array Map Set Path2D".split())
# (2026-12-09, ^report(87)'s code page) Fumola and Rust, by a block's data-lang only (never guessed)
FU_KW = set(("func let if else switch case thunk force do within space prim public type return null true false and or not "
             "module import var assert debug_show").split())
FU_FN = set("arrayPushBack arrayConcat arraySlice arraySort arraySplitAt size clockMicros".split())
RS_KW = set(("fn let mut if else while for in loop match return pub use impl struct enum mod as ref move where self Self "
             "Some None Ok Err true false").split())
RS_FN = set("Vec Option Result Ordering Value Value_ peek next push extend split_off with_capacity into_iter".split())
# (2026-12-12, ^report(92)'s code page) Python, by data-lang only: a report's bench generators
PY_KW = set(("def return if elif else for while in not and or is import from as with lambda None True False class try except "
             "finally raise pass yield global").split())
PY_FN = set("print len range int str float sorted open os environ get".split())
# (2026-12-12, ^report(92)'s appendix) shell commands, by data-lang only: a "# ..." to the line's end is a comment
SH_KW = set("cd git cargo python3 node npm export then fi for do done if else".split())
SH_FN = set("clone checkout run build open".split())
# (2026-12-13, ^report(97)) Lean 4, by data-lang only: "--" to the line's end and /- ... -/ are comments
LN_KW = set(("def theorem inductive structure where match with fun let in if then else do mutual end namespace open import "
             "deriving by instance class abbrev partial for return pure throw true false some none").split())
LN_FN = set(("eval forceNamed repair evaluate walk putNode signal newEdge setSignaled tick ev withRule "
             # (adapton-lean's Exp constructors, so a form reads the same in a listing and in a table)
             "put get force thunk poke peek within sym symCall symTag symOf symLevel var lam app fix lett nat bool unit prim ite "
             "pair fst snd nil cons caseList caseOpt").split())
# (2026-12-15, ^report(100)) Reason and OCaml, by data-lang only: Hazel's own source (Reason) and adapton-ml (OCaml);
# OCaml's comments are (* ... *), Reason's /* ... */
RE_KW = set(("let rec and in fun switch if else type module open include mutable when as of true false try exception "
             "assert lazy external private constraint struct sig functor begin end then with match function method object").split())
RE_FN = set(("Some None Ok Error ref incr ignore fst snd not List Array Option Id Map Ctx Exp Pat Statics Adapton Engine Symbol "
             "Printf Stdlib force thunk memo get put cell cell_at").split())
OPS = ["===", "!==", "<-", "->", "=>", ":=", "::", "==", "!=", "<=", ">=", "&&", "||", "+.", "-.", "*.", "/.", "<.", ">.", "==."]

def tokens(text, lang):
    """the text's tokens: (class or None, text)"""
    rules = []
    if lang == "hazel": rules.append(("com", re.compile(r"#[^#\n]*#?")))
    elif lang in ("python", "bash"): rules.append(("com", re.compile(r"#[^\n]*")))
    elif lang == "lean": rules += [("com", re.compile(r"--[^\n]*")), ("com", re.compile(r"/-[\s\S]*?-/"))]
    elif lang == "ocaml": rules.append(("com", re.compile(r"\(\*[\s\S]*?\*\)")))
    else: rules += [("com", re.compile(r"//[^\n]*")), ("com", re.compile(r"/\*[\s\S]*?\*/"))]
    rules += [("str", re.compile(r'"(\\.|[^"\\\n])*"?')), ("str", re.compile(r"'(\\.|[^'\\\n])*'?" if lang == "js" else r"(?!x)x")),
              ("str", re.compile(r"`[^`]*`?" if lang == "js" else r"`[A-Za-z_]\w*" if lang == "fumola" else r"(?!x)x")),
              ("num", re.compile(r"\d+(\.\d*)?([eE][-+]?\d+)?")), ("w", re.compile(r"[A-Za-z_$][A-Za-z0-9_$']*")),
              ("op", re.compile("|".join(re.escape(o) for o in sorted(OPS, key=len, reverse=True))))]
    out, i, n = [], 0, len(text)
    while i < n:
        for k, rx in rules:
            m = rx.match(text, i)
            if m and m.end() > i:
                w = m.group(0)
                if k == "w":
                    kw, fn = {"hazel": (HZ_KW, HZ_FN), "fumola": (FU_KW, FU_FN), "rust": (RS_KW, RS_FN), "python": (PY_KW, PY_FN), "bash": (SH_KW, SH_FN), "lean": (LN_KW, LN_FN), "reason": (RE_KW, RE_FN), "ocaml": (RE_KW, RE_FN)}.get(lang, (JS_KW, JS_FN))
                    k = "kw" if w in kw else "fn" if w in fn else "ty" if w[0].isupper() else None
                if k == "num" and i > 0 and (text[i - 1].isalnum() or text[i - 1] in "_$"): k = None   # (a digit inside a name, as x1)
                out.append((k, w)); i = m.end(); break
        else:
            out.append((None, text[i])); i += 1
    return out

def lang_of(attrs, text):
    m = re.search(r'data-lang="(\w+)"', attrs)
    if m: return "js" if m.group(1) in ("js", "javascript") else m.group(1) if m.group(1) in ("fumola", "rust", "python", "bash", "lean", "reason", "ocaml") else "hazel"
    # (a case's arms are => in Hazel too, so => counts for neither)
    hz = len(re.findall(r"#[^#\n]+#|\bin\s*$|\bfun\b|\bthen\b|\bcase\b|\bend\b|\blet \w+ :|[-+*/<>]\.|<-|:=|use Float in|\btype\b \w+ =", text, re.M))
    js = len(re.findall(r"\bconst\b|\bfunction\b|\bvar\b|;\s*$|===|!==|//|\breturn\b|[{}]", text, re.M))
    return "js" if js > hz else "hazel"

def colour(inner, lang, tag="span"):
    parts = re.split(r"(<[^>]+>)", inner)
    out = []
    for p in parts:
        if p.startswith("<"): out.append(p); continue
        for k, w in tokens(html.unescape(p), lang):
            e = html.escape(w, quote=False)
            out.append(f'<{tag} class="sx sx-{k}">{e}</{tag}>' if k else e)
    return "".join(out)

PRE = re.compile(r'(<pre\b[^>]*\bclass="[^"]*\bcode\b[^"]*"[^>]*>)(.*?)(</pre>)', re.S)
OURS = re.compile(r'<span class="sx sx-\w+">(.*?)</span>', re.S)
# (code drawn in a figure: an SVG's text set in a monospace class, as the reports' figures of code are; its language told from all
# of the figure's code lines together, and a line coloured only when it looks like code, so a figure's numbers and labels stay plain)
SVG = re.compile(r"<svg\b.*?</svg>", re.S)
TXT = re.compile(r'(<text\b[^>]*\bclass="[^"]*\bmono\b[^"]*"[^>]*>)(.*?)(</text>)', re.S)
OURS_T = re.compile(r'<tspan class="sx sx-\w+">(.*?)</tspan>', re.S)
CODELIKE = re.compile(r"[(){}\[\];=<>+*/%,·]")   # (brackets, =, operators, commas: a label such as "120.4 tiles" or "#974b0c" has none)

def add(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(re.escape(B) + r".*?" + re.escape(E), "", s, flags=re.S)
    n = {"hazel": 0, "js": 0}
    # (a listing may hold two languages, a paragraph each: Hazel, a blank line, then the JavaScript it compiles to; so each
    # paragraph is told and coloured on its own, unless the block says its language)
    def one(m):
        inner = OURS.sub(r"\1", m.group(2)); fixed = re.search(r'data-lang="(\w+)"', m.group(1)); out = []; langs = set()
        for i, part in enumerate(re.split(r"(\n[ \t]*\n)", inner)):
            if i % 2 or not part.strip(): out.append(part); continue
            lang = lang_of(m.group(1), html.unescape(re.sub(r"<[^>]+>", "", part))); langs.add(lang); out.append(colour(part, lang))
        for l in (langs if not fixed else {lang_of(m.group(1), "")}): n[l] = n.get(l, 0) + 1
        return m.group(1) + "".join(out) + m.group(3)
    s = PRE.sub(one, s)
    # (2026-12-13, ^report(97)'s tables: inline code with a data-lang is coloured in that language, as a listing is)
    def inline(m):
        lang = lang_of(m.group(1), ""); n[lang] = n.get(lang, 0) + 1
        return m.group(1) + colour(OURS.sub(r"\1", m.group(2)), lang) + m.group(3)
    s = re.sub(r'(<code\b[^>]*\bdata-lang="\w+"[^>]*>)(.*?)(</code>)', inline, s, flags=re.S)
    nf = [0]
    def fig(m):
        svg = m.group(0); texts = TXT.findall(svg)
        if not texts: return svg
        plain = lambda x: html.unescape(re.sub(r"<[^>]+>", "", OURS_T.sub(r"\1", x)))
        code = [plain(t[1]) for t in texts if CODELIKE.search(plain(t[1]))]
        if not code: return svg
        lang = lang_of("", "\n".join(code)); nf[0] += 1
        def one_t(t):
            inner = OURS_T.sub(r"\1", t.group(2))
            return t.group(1) + (colour(inner, lang, "tspan") if CODELIKE.search(plain(inner)) else inner) + t.group(3)
        return TXT.sub(one_t, svg)
    s = SVG.sub(fig, s)
    n["figures"] = nf[0]
    if any(n.get(l) for l in ("hazel", "js", "fumola", "rust", "python", "bash", "lean", "reason", "ocaml", "figures")): s = s.replace("</head>", STYLE + "\n</head>", 1)
    open(path, "w", encoding="utf-8").write(s)
    print(f"syntax: {path}: {n['hazel']} Hazel listings, {n['js']} JavaScript, {n.get('fumola', 0)} Fumola, {n.get('rust', 0)} Rust, {n.get('python', 0)} Python, {n.get('lean', 0)} Lean, {n.get('reason', 0)} Reason, {n.get('ocaml', 0)} OCaml, {n['figures']} figures of code")

if __name__ == "__main__":
    for p in sys.argv[1:]: add(p)
