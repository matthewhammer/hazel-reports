#!/usr/bin/env python3
"""Close a report of the series: a last section, "Since this report", that points to the reports that came after it in its own
line of work and says where that work went, and its mark "work in progress" turned to "closed" (Matthew, 2026-12-01: "Let's say
that the current set of WIP reports are going to change from the current set, to reports 74---78. For the others, let's add
forward references to the reports that have come since, and any other final material to say how the work is continuing forward.")

  python3 tools/close_reports.py NNN [NNN ...]     each NNN/index.html closed (idempotent: between markers)
  python3 tools/close_reports.py all               every report of LINES

Each report's build.sh calls it after its other tools, so a rebuild keeps the section."""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOSED = "2026-12-01"
OPEN = [74, 75, 76, 77, 78]
B, E = "<!-- since: begin (tools/close_reports.py) -->", "<!-- since: end -->"

def ref(n):
    return f'<a href="../{n:03d}/"><code class="ref"><b>^report(</b>{n}<b>)</b></code></a>'

def refs(ns):
    ns = list(ns)
    return ", ".join(ref(n) for n in ns[:-1]) + (" and " if len(ns) > 1 else "") + ref(ns[-1]) if ns else ""

STILL = ("The reports still open, revised as the work goes: " + ref(74) + " (cells and actions in Hazel), " + ref(75) + " (Gnome world’s drawing in Hazel), "
         + ref(76) + " (a tour of Gnome world’s Hazel), " + ref(77) + " (its structure, and the way to a livelit) and " + ref(78) + " (Hazel’s call).")

# each line of work: its reports, and where it went
LINES = {
  "the editor’s speed, and the PRs for it": ([21, 23, 24, 26, 31, 35, 36, 38, 48, 53, 58],
    "The costs this line measured were not cut one at a time in the end: Hazel was compiled instead. hazel-jit ran livelits’ views and then whole slides "
    f"({ref(45)}, {ref(50)}, {ref(52)}), gave the interpreter’s answers ({ref(54)}), and is now hazelgrove/hazel#2859 for dev ({ref(65)}), on top of "
    f"#2873, Hazel’s arrays, cells and actions ({ref(74)}), with #2857, the npm package, on top of it. Where the work goes on: whole programs moved into Hazel "
    f"and compiled, Gnome world first ({ref(75)} to {ref(78)})."),
  "Hazel as a JavaScript library, and game scripts in it": ([25, 27, 28, 29, 30, 32, 33, 34, 39, 40, 43, 44],
    f"The library became the hazeljs package on npm, with hazel-jit inside it ({ref(63)}, {ref(67)}); Gnome world became the larger Hazlet, its rules "
    f"and then its drawing in Hazel ({ref(64)}, {ref(70)}, {ref(75)}). Where the work goes on: the rest of Gnome world’s JavaScript into Hazel, toward "
    f"a livelit of the whole game ({ref(77)}), with Hazel calling the page’s own objects ({ref(78)})."),
  "hazel-jit": ([45, 46, 47, 49, 50, 51, 52, 54, 55, 56, 57, 65, 72],
    f"hazel-jit is hazelgrove/hazel#2859 for dev, stacked on #2873’s arrays, cells and actions ({ref(74)}), and inside the hazeljs package (#2857). "
    f"In Gnome world it compiles the rules and every part of the drawing ({ref(75)}); its action mode writes the page’s arrays in place, and, on trial, "
    f"<code>call</code> lets compiled Hazel call the page’s objects themselves ({ref(78)})."),
  "the games, and how fast Hazel runs them": ([60, 61, 62, 63, 67],
    f"The games became hazeljs-examples, the jit’s corpus ({ref(63)}, {ref(67)}, {ref(72)}); Gnome world grew among them, and its Hazel is now most of "
    f"what it draws ({ref(75)}), on the way to a livelit of the whole game ({ref(77)})."),
  "Gnome world, a piece at a time": ([64, 68, 69, 70, 71, 73],
    f"Arrays, cells and actions ({ref(74)}) made the water one action, near JavaScript’s time; then all twenty-seven parts of the drawing moved into "
    f"Hazel, every pixel the same ({ref(75)}), toured in its code ({ref(76)}); the JavaScript left is surveyed, with the way to a livelit ({ref(77)}), "
    f"and <code>call</code> covers most of it ({ref(78)})."),
  "the meetings with Cyrus": ([20, 37, 42, 66],
    f"The work since the last of these meetings is in the reports still open; the next agenda will follow from them."),
  "Week in Hazel’s credits": ([22], f"No report followed on it; the series turned to hazel-jit and to Gnome world ({ref(45)} on)."),
  "a grammar livelit": ([41], f"No report followed on it yet; the livelits’ work went to hazel-jit for livelits ({ref(57)}) and to a livelit of a whole game ({ref(77)})."),
  "an open font for Hazel": ([59], "No report followed on it: the choice of a font is the team’s."),
}

def section(n):
    for name, (ns, went) in LINES.items():
        if n in ns:
            later = [m for m in ns if m > n][:5]
            first = (f"<p><b>Closed {CLOSED}. In the same line of work ({name}), after this report: {refs(later)}.</b></p>" if later
                     else f"<p><b>Closed {CLOSED}. This was the last report in its line of work ({name}).</b></p>")
            return f'{B}\n<h2 id="since">Since this report</h2>\n{first}\n<p>{went}</p>\n<p>{STILL}</p>\n{E}'
    return None

def close(n):
    p = os.path.join(ROOT, f"{n:03d}", "index.html")
    if not os.path.exists(p): return f"{n:03d}: no page"
    s = open(p, encoding="utf-8").read()
    sec = section(n)
    if sec is None: return f"{n:03d}: not in LINES"
    s = re.sub(re.escape(B) + r".*?" + re.escape(E) + r"\n?", "", s, flags=re.S)
    i = s.rfind("</main>")
    if i < 0: return f"{n:03d}: no </main>"
    s = s[:i].rstrip() + "\n\n" + sec + "\n" + s[i:]
    s = re.sub(r'<span class="wip">work in progress</span>', f'<span class="closed">closed {CLOSED}</span>', s)
    open(p, "w", encoding="utf-8").write(s)
    return f"{n:03d}: closed"

if __name__ == "__main__":
    ns = sorted({m for ns, _ in LINES.values() for m in ns}) if sys.argv[1:] == ["all"] else [int(a) for a in sys.argv[1:]]
    for n in ns: print(close(n))
