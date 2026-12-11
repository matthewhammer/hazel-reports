// Paste into javascript_tool on the livelit's page (a build.hazel.org slide, opened with &frames=timer so a hidden
// pane still ticks). Records every frame the page draws, as drawn: the livelit's SVG (outerHTML) and a side panel's
// text, each with its time, only when something changed (a MutationObserver over the page). Then gzips the lot and
// leaves it base64 in window.__b64. Next call: location.href = 'http://localhost:8091/#capture.gz.b64=' + window.__b64
// (frame_sink.py saves it; a public page cannot fetch, frame or open localhost, but it can navigate there).
// Set these four for the demo:
const SVG = () => [...document.querySelectorAll('svg')].find(s => s.getAttribute('viewBox') === '0 0 600 1000');  // the livelit's drawing
const INFO = () => { const t = document.body.innerText; return [/score \d+/, /balls \d+[^\n]*/, /games played \d+/].map(r => (t.match(r) || [''])[0]).join('\u0003'); };
const ROWS = () => [...document.querySelectorAll('tbody tr')].slice(0, 14).map(r => [...r.cells].map(c => c.innerText).join('\t')).join('\n');
const START = () => [...document.querySelectorAll('button')].find(b => /make history|📜 stop/.test(b.innerText));  // pressed to start, and to stop
const SECONDS = 15;

window.__frames = []; const t0 = performance.now(); let last = '';
const snap = () => { const s = SVG(); if (!s) return; const h = s.outerHTML, i = INFO(), r = ROWS(); const key = h + i + r; if (key === last) return; last = key;
  window.__frames.push((performance.now() - t0).toFixed(1) + '\u0001' + getComputedStyle(s).backgroundColor + '\u0001' + h + '\u0001' + i + '\u0001' + r); };
const mo = new MutationObserver(snap); mo.observe(document.body, {subtree: true, childList: true, attributes: true, characterData: true});
snap(); START().click();
await new Promise(r => setTimeout(r, SECONDS * 1000));
mo.disconnect(); if (/stop/.test(START().innerText)) START().click();
const n = window.__frames.length, dur = parseFloat(window.__frames[n - 1].split('\u0001')[0]);
const blob = new Blob([window.__frames.join('\u0002')]);
const buf = await new Response(blob.stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer();
const u8 = new Uint8Array(buf); let bin = ''; for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
window.__b64 = btoa(bin).replace(/=+$/, '');
[n, dur, (n / dur * 1000).toFixed(1) + ' frames/s', blob.size, buf.byteLength, window.__b64.length]
