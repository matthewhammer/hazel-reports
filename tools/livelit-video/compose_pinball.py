# The report's pinball video: the page's own SVG frames (captured as drawn, 58.8 a second), each beside the
# score and the history table's rows as the page showed them, resampled to 60 fps
import base64, gzip, html, os, re, sys
S = sys.argv[1]
b = open(f"{S}/frames/capture.gz.b64").read().strip(); b += "=" * (-len(b) % 4)
frames = gzip.decompress(base64.b64decode(b)).decode("utf-8").split("\u0002")
EMOJI = re.compile("[🀀-🿿☀-➿️‍]")
E = lambda s: html.escape(EMOJI.sub("", s).strip(), quote=True)
def compose(f):
    t, bg, svg, info, rows = f.split("\u0001")
    svg = re.sub(r'^<svg\b[^>]*>', lambda m: '<svg x="20" y="20" width="600" height="1000" viewBox="0 0 600 1000">', svg, count=1)
    board, score, balls, games = (info.split("\u0003") + ["", "", "", ""])[:4]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="1040" viewBox="0 0 1040 1040">',
           '<rect width="1040" height="1040" fill="#14161c"/>', f'<rect x="20" y="20" width="600" height="1000" rx="8" fill="{bg}"/>', svg]
    y = 54
    def text(s, size=18, weight="400", fill="#e8e6e3", x=650):
        nonlocal y
        out.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}">{E(s)}</text>'); y += size + 10
    text("Pinball in Hazel", 24, "700"); text("📜 make history · foreign state", 16, fill="#a2a9b3")
    y += 10; text(score or "", 18); text(balls or "", 18); text(games or "", 18, "600", "#ffd166")
    y += 16; text("history (the second livelit, a query", 15, fill="#a2a9b3"); text("of q.history, refreshed every 2 s)", 15, fill="#a2a9b3"); y += 6
    rs = [r.split("\t") for r in rows.split("\n") if r.strip()]
    if not rs: text("No finished games yet", 15, fill="#a2a9b3")
    for r in rs[:14]:
        date, board_, secs, sc = (r + ["", "", "", ""])[:4]
        out.append(f'<text x="650" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="14" fill="#e8e6e3">{E(board_[:22])}</text>'
                   f'<text x="905" y="{y}" font-family="DejaVu Sans Mono, monospace" font-size="14" fill="#e8e6e3" text-anchor="end">{E(secs)}</text>'
                   f'<text x="1010" y="{y}" font-family="DejaVu Sans Mono, monospace" font-size="14" fill="#e8e6e3" text-anchor="end">{E(sc)}</text>')
        y += 22
    out.append(f'<text x="650" y="1015" font-family="DejaVu Sans, sans-serif" font-size="12" fill="#6b7280">t = {float(t) / 1000:.2f} s · frames as the page drew them</text>')
    out.append("</svg>")
    return float(t), "".join(out)
ts = []
for i, f in enumerate(frames):
    t, s = compose(f); ts.append(t)
    open(f"{S}/vid/u/{i:05d}.svg", "w").write(s)
# 60 fps: each output frame is the newest captured frame at its time
n = int(ts[-1] / 1000 * 60) + 1; j = 0
for k in range(n):
    while j + 1 < len(ts) and ts[j + 1] <= k * 1000 / 60: j += 1
    dst = f"{S}/vid/f/{k:05d}.svg"
    if os.path.lexists(dst): os.remove(dst)
    os.symlink(f"{S}/vid/u/{j:05d}.svg", dst)
print(len(frames), "frames captured;", n, "at 60 fps;", f"{ts[-1]/1000:.2f} s")
