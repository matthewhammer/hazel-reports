#!/usr/bin/env python3
"""^report(90): Foreign nodes after the 2026-12-11 meeting with Cyrus: aside renamed foreign, a minimal slide on how
to use one and how its queries work, pinball's 📜 make history (the history table seen filling, ^ticket(1014)), the
dataflow out of a foreign node, and a 60 fps video made from the page's own frames (tools/livelit-video). Matthew,
2026-12-11: "can you please create a report with screenshots of you doing all of this?" Writes 090/index.html."""
import html, json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Foreign Nodes: One Slide, a History That Fills, and the Dataflow Out"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json")))["090"]
PR = "https://github.com/hazelgrove/hazel/pull/3010"
BUILD = "https://build.hazel.org/trial/994-pinball-livelit/"
SLIDE = open(os.path.join(HERE, "data", "foreign.hz")).read().rstrip()

def box(x, y, w, h, title, sub="", fill="var(--paper)"):
    t = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="var(--line)" stroke-width="1.5"/>'
    t += f'<text class="small" x="{x + w / 2}" y="{y + (h / 2 if not sub else h / 2 - 5)}" text-anchor="middle" font-weight="600">{E(title)}</text>'
    if sub: t += f'<text class="small" x="{x + w / 2}" y="{y + h / 2 + 11}" text-anchor="middle">{E(sub)}</text>'
    return t
def arrow(x1, y1, x2, y2, label="", dy=-6):
    t = f'<line x1="{x1}" y1="{y1}" x2="{x2 - 6}" y2="{y2}" stroke="var(--muted)" stroke-width="1.5"/><path d="M{x2 - 7} {y2 - 4} L{x2} {y2} L{x2 - 7} {y2 + 4} z" fill="var(--muted)"/>'
    if label: t += f'<text class="small" x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 + dy}" text-anchor="middle">{E(label)}</text>'
    return t
def fig_flow():
    g = lambda c: f"color-mix(in srgb, {c} 14%, var(--paper))"
    o = [box(10, 20, 230, 48, "the text", "foreign(key, snapshot)"),
         box(10, 110, 230, 48, "the store, under the key", "the live Hazel value", g("var(--good)")),
         arrow(125, 68, 125, 110, ""), '<text class="small" x="132" y="94">the editor reads the key</text>',
         box(300, 110, 170, 48, "a tick", "the compiled update"),
         arrow(300, 134, 240, 134, "") , box(300, 20, 170, 48, "this use's view", "drawn again"),
         arrow(385, 110, 385, 68, ""),
         box(530, 20, 250, 48, "the program asks", "let q = score(2.)  (2 s)"),
         box(530, 110, 250, 48, "a checkpoint", "the compiled run, the store's value given", g("var(--good)")),
         arrow(655, 68, 655, 110, "period passed"),
         arrow(240, 150, 530, 150, "after an update", 14),
         box(530, 200, 250, 48, "the expansion", "q.current, q.history: plain Hazel"),
         arrow(655, 158, 655, 200, ""),
         box(530, 290, 250, 48, "^history's splice (q.history)", "its rows, new from the run", g("var(--good)")),
         arrow(655, 248, 655, 290, ""),
         box(300, 290, 170, 48, "the table's view", "eval_splice(m.rows)"),
         arrow(530, 314, 470, 314, ""),
         box(10, 290, 230, 48, "not refreshed", "the program's value; probes", g("var(--warn)")),
         '<text class="small" x="125" y="360" text-anchor="middle">(full runs only: they see the snapshot)</text>']
    return ('<svg class="fig" viewBox="0 0 790 372" role="img" aria-label="Dataflow out of a foreign node: the text names a key and a snapshot; the store holds the live value; ticks update it and redraw the use; the program asks with a period; a checkpoint runs the compiled program with the store’s value; the expansion is read with plain Hazel; the history table’s splice takes its rows from that run; the program’s own value and probes are not refreshed">'
            + "".join(o) + "</svg>")

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 090 · livelits · 2026-12-11, revised {updated} MST · <span class="wip">work in progress</span> · after <a href="../086/">report 086</a> and <a href="../089/">the 12-11 agenda</a></p>
<h1>{TITLE}</h1>
<p class="sub">After the meeting with Cyrus on 2026-12-11 (^report(89)): what was done that afternoon on <a href="{PR}">#3010</a>, with the evidence, as Matthew asked.</p>
<p class="main-idea"><b>Main idea. A foreign node keeps a livelit’s data beside the program as an ordinary Hazel value, and the program reads it with ordinary Hazel at a staleness it chooses. Renamed from “aside”, shown in one minimal slide, and checked end to end: pinball’s history table, which had never shown a row in Matthew’s tests, filled with 9 games in 14 seconds.</b></p>
<ul class="findings">
<li><b>Renamed:</b> <code>foreign(key, snapshot)</code>, with <code>aside(…)</code> still read (section 1).</li>
<li><b>One slide</b> shows the form, the store, a query and a checkpoint (section 2).</li>
<li><b>📜 make history</b> plays to finish games, not to win; the table filled, refreshed every 2 s (section 3).</li>
<li><b>Each checkpoint</b> takes 1.3 to 3.2 ms while the history grows, measured one by one (section 6).</li>
<li><b>The video</b> is 60 fps from the page’s own frames (section 4).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#rename">The rename</a></li>
<li>2. <a href="#slide">The slide: data beside the program</a></li>
<li>3. <a href="#history">Pinball: 📜 make history</a></li>
<li>4. <a href="#video">The video, and how it was made</a></li>
<li>5. <a href="#flow">The dataflow out of a foreign node</a></li>
<li>6. <a href="#open">Open</a></li>
</ol>

<h2 id="rename">1. The rename</h2>
<p><b>Cyrus asked to rename <i>aside</i> to <i>foreign</i>, as in foreign data. Both names are read, so saved slides keep working.</b></p>
<ul>
<li>The five places that recognized <code>aside(…)</code> (LivelitProj’s key and text write, HazelJit’s run parameter, HazelJitValue, UserLivelit’s splices) match <code>Var("foreign" | "aside")</code>; a checkpoint that must write the text writes the name the use already has.</li>
<li>The game slides say <code>foreign</code>, titled <i>Pinball, Foreign State</i> and <i>Gnome Dig, Foreign State</i>.</li>
<li>Commits b7fc1ef7b3 to 849425ac89 on <code>trial/994-foreign</code>, then fast-forwarded onto #3010’s branch.</li>
</ul>

<h2 id="slide">2. The slide: data beside the program</h2>
<p><b><i>Livelits / Foreign: Data Beside the Program</i> keeps a small database, a title and a list of sightings, as a foreign Hazel value, and reads it with ordinary Hazel: a labeled field, a component, a list position, list functions.</b> Its source, whole:</p>
<pre class="code" data-lang="hazel">{E(SLIDE)}</pre>
<ul>
<li><b>Checked in the browser pane</b> on the branch’s build: no errors (one warning); two clicks made two compiled checkpoint steps and no text writes, and the answer livelit showed “sightings: 2 in all, 1 robins, the newest a heron”. The program’s own value at the bottom still showed the snapshot’s “…the newest a wren”: a checkpoint redraws livelits, not the program’s value.</li>
<li><b>Two fixes found that way:</b> strings compare with <code>==</code> on this branch (<code>$==</code> was an error); and the store starts from the livelit’s <code>init</code>, not the snapshot, so the slide’s <code>init</code> now holds the same two rows.</li>
<li><b>Queries are ordinary Hazel</b> (Matthew, from the meeting): with Andrew’s standard library (#2687), <code>filter</code> and <code>length</code> read <code>List.filter</code> and <code>List.length</code>; later, for data another system holds, the same forms could be translated into that system’s queries.</li>
</ul>

<h2 id="history">3. Pinball: 📜 make history</h2>
<p><b>A mode that plays to finish games fast, not to win, so the history table can be checked in seconds. In 14 seconds it finished 9 games, and the table showed their rows.</b></p>
<ul>
<li><b>How it plays:</b> no flipper is pressed; every ball is launched at once as hard as it goes; 30 game steps a frame (a bound in work, with no look-ahead, unlike the robot that froze a session on 12-08); a game that ends, or passes 2 minutes of game time, adds its row, and the next board’s game begins.</li>
<li><b>Checked in the browser pane</b> with <code>&amp;frames=timer</code> (a hidden pane pauses animation frames): 752 updates, 2.8 ms each with its 30 steps; 8 checkpoints, 0 text writes; rows such as “Castle, two floors · 0:56 · 3580”.</li>
<li><b>Try it:</b> <a href="{BUILD}?slide=livelits-pinball-foreign-state&amp;hud&amp;fresh=1">Pinball, Foreign State</a>, then 📜 make history under the table. #3010’s description has the steps.</li>
</ul>
<div style="display: flex; gap: 0.6em; flex-wrap: wrap">
<figure style="flex: 1 1 240px; margin: 0"><img src="img/still-00060.png" alt="The run at 1 second: the first board, no finished games yet" style="max-width: 100%"><figcaption>1 s: the first game, no rows yet.</figcaption></figure>
<figure style="flex: 1 1 240px; margin: 0"><img src="img/still-00500.png" alt="The run at 8.3 seconds: games played 8, six rows in the history" style="max-width: 100%"><figcaption>8.3 s: 8 games played; the table, refreshed every 2 s, shows 6.</figcaption></figure>
<figure style="flex: 1 1 240px; margin: 0"><img src="img/still-00895.png" alt="The run at 14.9 seconds: more rows in the history" style="max-width: 100%"><figcaption>14.9 s: the table keeps up within 2 s.</figcaption></figure>
</div>

<h2 id="video">4. The video, and how it was made</h2>
<p><b>The frames as the page drew them, recomposed at 60 fps: 884 frames in 15.0 seconds (58.8 a second), the pinball table’s own SVG beside the score and the history rows the page showed. Not a screen recording.</b></p>
<figure><video src="img/pinball-make-history.mp4" controls loop muted playsinline style="max-width: 100%; width: 520px"></video>
<figcaption>Figure 1. 📜 make history, 15 s at 60 fps (1040 × 1040, 653 KB).</figcaption></figure>
<ul>
<li><b>Capture:</b> a MutationObserver in the page keeps each frame’s SVG and the panel’s text when anything changes; 6.1 MB of SVG gzips to 76 KB.</li>
<li><b>Hand-over:</b> a public page may not fetch, frame or open localhost, but it may navigate there; the data rides in the URL to a receiver on the laptop.</li>
<li><b>Render:</b> one SVG per frame, resampled to 60 fps, rendered by ffmpeg’s librsvg decoder and encoded as H.264.</li>
<li><b>Kept for next time:</b> <code>tools/livelit-video/</code> (capture.js, frame_sink.py, compose_pinball.py, README), for other livelit demos (Matthew’s ask).</li>
<li><b>Screenshots:</b> the browser pane was hidden, and a hidden pane’s Hazel did not lay out at a larger size, so the stills above are frames of the video, not screenshots.</li>
</ul>

<h2 id="flow">5. The dataflow out of a foreign node</h2>
<p><b>The text names the data; the store holds it; the program asks with a period; a checkpoint runs the compiled program with the stored value; ordinary Hazel reads the answer; a second livelit shows it.</b></p>
<figure>{fig_flow()}
<figcaption>Figure 2. Pinball’s foreign node, from the text to the history table. Green: work done per tick or per checkpoint, never a text edit. Amber: what a checkpoint does not refresh.</figcaption></figure>

<h2 id="open">6. Open</h2>
<ol>
<li><b>No checkpoint hitch, corrected:</b> a first run’s counters gave 1,448 ms over 8 checkpoints, about 180 ms each on average; measured one checkpoint at a time in a second run, 7 checkpoints during 📜 make history took 1.3 to 3.2 ms each, within report 86’s 2 to 7 ms. The first run’s total most likely held one cold compile of the slide (not confirmed).</li>
<li><b>The store’s start:</b> from the livelit’s <code>init</code>, not from the use’s snapshot; should a foreign node start from its snapshot?</li>
<li><b>Pinball by the clock:</b> it still takes a step a frame, so a 165 Hz screen runs it fast; its clock-paced slide did not load (bisected on 3e4bc734a1).</li>
<li><b>Sharing scores:</b> the history lives for the page’s session; the Hazel world tree is where it should go.</li>
</ol>
</main></body>'''

EXTRA = """
  pre.code { overflow-x: auto; font-size: 0.78em; max-height: 36em; }
  .main-idea { border-left: 4px solid var(--accent, #2563eb); padding: 0.4em 0 0.4em 0.9em; margin: 1.2em 0 0.6em; }
  ul.findings { margin-top: 0.3em; } ul.findings li { margin: 0.25em 0; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)
import base64
TB = base64.b64encode(open(os.path.join(HERE, 'img', 'thumb-still.png'), 'rb').read()).decode()
thumb = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><style>.bg{fill:#fff}.t{font:700 15px system-ui,sans-serif;fill:#1f2328}.m{font:10px system-ui,sans-serif;fill:#5b6470}'
         '@media (prefers-color-scheme: dark){.bg{fill:#16181d}.t{fill:#e8e6e3}.m{fill:#a2a9b3}}</style><rect class="bg" width="320" height="200"/>'
         '<text class="t" x="16" y="30">Foreign nodes</text><text class="m" x="16" y="48">data beside the program, read by plain Hazel</text>'
         f'<image href="data:image/png;base64,{TB}" x="170" y="60" width="130" height="130"/></svg>\n')
for _n in ("thumb.svg", "thumb-light.svg", "thumb-dark.svg"): open(os.path.join(HERE, "img", _n), "w").write(thumb)
json.dump({"title": TITLE, "blurb": BLURB, "builds": {"trial/994-pinball-livelit": PR}, "files": ["gen090.py"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 090/index.html;", updated)
