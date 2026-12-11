# A livelit demo as a video, frame for frame

Made 2026-12-11 for pinball's 📜 make history (^report(90), the Slack invitation); Matthew: "please save this
workflow as something that we will do in the future, for other livelit demos". No screen recorder and no headless
browser (the laptop's rule): the page records its own frames as it draws them, and ffmpeg renders them at 60 fps.
Pinball's run: 884 frames in 15.0 s (58.8 a second), 6.1 MB of SVG, 76 KB gzipped.

1. **A receiver on localhost.** `.claude/launch.json` entry `frame-sink`: `python3 frame_sink.py <out-dir>` on port
   8091, started with `preview_start` (never by Bash). It saves POSTs, and its page saves what arrives in its URL hash.
2. **Open the demo** in the browser pane, in a tab of its own (`tabs_create`, then `navigate`): the slide with
   `&fresh=1&frames=timer` (a hidden pane pauses animation frames; the timer keeps the livelit ticking).
3. **Capture:** paste `capture.js` into `javascript_tool`, after setting its four selectors (the drawing, the side
   panel's text, the rows, the start button) and the length. It returns the frame count and rate.
4. **Hand it over:** `location.href = 'http://localhost:8091/#capture.gz.b64=' + window.__b64` in the same tab.
   Fetch, iframes and popups to localhost are all blocked from a public page; a top-level navigation is not, and a
   URL holds ~2 MB. The file lands in `<out-dir>/capture.gz.b64`.
5. **Compose:** `python3 compose_pinball.py <dir>` (the dir holding `frames/`): one SVG per captured frame (the
   page's own drawing beside a panel of its text), then a 60 fps sequence of symlinks, each output frame the newest
   captured frame at its time. Adapt the panel for another demo. Fonts: DejaVu Sans; emoji stripped (librsvg draws
   them as boxes, and Noto Color Emoji takes over the digits).
6. **Check one frame** before the rest: `ffmpeg -c:v librsvg -i vid/f/00500.svg -frames:v 1 test.png`, and look.
7. **Render:** `nice -n 10 taskset -c 0-1 ffmpeg -framerate 60 -c:v librsvg -i vid/f/%05d.svg -c:v libx264 -crf 22
   -pix_fmt yuv420p -movflags +faststart out.mp4` (in the background).

Say what it is wherever it is shown: the frames as the page drew them, recomposed, not a screen recording.
