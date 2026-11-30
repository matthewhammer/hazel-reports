// ^report(75): Hazel's part of the sky, as the page compiled it (the sky-frames job kept its text and the runtime's), with each cost
// taken out by hand, against the all-JavaScript sky's own computing (world/app.js's sky, its canvas a stub); in Node on the laptop,
// so NOT a build of the page and not the browser's times: the shares are what it is for. Every variant's command buffer is compared
// with the page's compiled one, number for number, on 189 views first.
//   node --stack-size=8000 drivers/hand_variants.mjs <artifact folder> <hazeljs-examples folder> <out.json>
import fs from "node:fs";
import path from "node:path";
const [ART, EX, OUT] = process.argv.slice(2);
const P = path.join(ART, "profiles");
const SRC = fs.readFileSync(path.join(P, fs.readdirSync(P).find(f => /^sky-compiled-\d+\.js$/.test(f))), "utf8");
const RT = fs.readFileSync(path.join(P, fs.readdirSync(P).find(f => /^runtime-\d+\.js$/.test(f))), "utf8");
// ---- the page's sky, its canvas a stub (as node/sky-check.mjs runs it)
const app = fs.readFileSync(path.join(EX, "world", "app.js"), "utf8");
const a = app.indexOf("// ---- sky: begin"), b = app.indexOf("// ---- sky: end");
const grab = re => app.match(re)[0];
const HELPERS = [grab(/const seededR = seed => [^\n]*\n/), grab(/const mixHex = \(h, to, t\) => [^\n]*\n[^\n]*\n/)].join("");
const stubCanvas = () => ({ getContext: () => stub });
const stub = { globalAlpha: 1, fillStyle: "", createLinearGradient: () => ({ addColorStop() {} }) };
for (const k of ["fillRect", "beginPath", "moveTo", "lineTo", "arc", "fill", "drawImage", "save", "restore", "rect", "clip", "stroke", "closePath"]) stub[k] = () => {};
const S = { seed: 7, rain: 0 };
const page = new Function("S", "newCanvas", "dropCanvas", "Q", "text", "TNOW", "WW", "SKY", "TCAP", "T",
  `let ctx = null; ${HELPERS}\n${app.slice(a, b)}\nreturn { SKYC, skyClouds, skyLayerJS, setCtx: g => { ctx = g; } };`)(S, stubCanvas, () => {}, new URLSearchParams(""), async () => "", () => 0, 896, 80, 56, 32);
page.setCtx(stub);
// ---- the variants of the compiled text
const STEP = "if (--$R.fuel < 0 || (($R.fuel & 16383) === 0 && performance.now() > $R.deadline)) $R.out(); ";
const builtins = js => js.replace(/\$R\.c2\(\$R\.b\["float_mod"\], /g, "$FM(").replace(/\$R\.c2\(\$R\.b\["float_max"\], /g, "Math.max(")
  .replace(/\(\$R\.b\["round"\]\)\(/g, "Math.round(").replace(/\(\$R\.b\["floor"\]\)\(/g, "Math.floor(").replace(/\(\$R\.b\["sin"\]\)\(/g, "Math.sin(");
const fields = js => js.replace(/\(([\w$]+) !== null && typeof \1 === "object" && \1\["(\w+)"\] !== undefined && \1\.\$h === undefined \? \1\["\2"\] : \$R\.dot\(\1, "\2"\)\)/g, "$1.$2");
const nth = js => js.replace(/\$R\.ln_nth\(([\w$]+), ([\w$]+)\)/g, "$1.$a[$1.$i + $2]").replace(/\$R\.ln_length\(([\w$]+)\)/g, "($1 === null ? 0 : $1.$a.length - $1.$i)");
const steps = js => js.split(STEP).join("").replace(/if \(\([\w$]+ & 1023\) === 0\) \{ \} /g, "");
const VARIANTS = [
  ["as the page compiled it", SRC],
  ["float_mod, round, floor, sin and float_max as JavaScript's own", builtins(SRC)],
  ["and each field read unguarded", fields(builtins(SRC))],
  ["and a list's element read in place (nth, length)", nth(fields(builtins(SRC)))],
  ["and no step counted", steps(nth(fields(builtins(SRC))))],
];
const make = js => { const R = eval(RT); R.fuel = 1e15; R.deadline = Infinity; const FM = (x, y) => x % y; return new Function("$R", "$FM", "return (" + js + ")($R);")(R, FM); };
const progs = VARIANTS.map(([name, js]) => { const v = make(js); return { name, v, changed: js.length !== SRC.length || js !== SRC }; });
// (the clouds made once, by the page's compiled clouds, and handed back as the converters hand them: segments over arrays)
const R0 = eval(RT);
const sky0 = progs[0].v.clouds.$d ? progs[0].v.clouds.$d(7) : progs[0].v.clouds(7);
const asSeg = l => (Array.isArray(l) ? R0.seg(l) : l);
const sky = { fair: asSeg(sky0.fair), storm: asSeg(sky0.storm) };
// ---- every variant's buffer the same as the page's compiled one
const views = [];
for (const [W, Hh] of [[800, 450], [1280, 720], [375, 667]]) for (const y of [0, 30, 60, 85, 98, 110, 125]) for (const st of [0, 0.35, 1]) for (const x of [0, 211.40625, 640.03125]) views.push({ w: W, h: Hh, s: 32, x, y, storm: st, drift: (x * 7.3 + y * 0.91) % 400 });
const paint = (p, v, buf, at) => { at[0] = 0; const f = p.v.paint.$d ? p.v.paint.$d(v, sky, buf, at) : p.v.paint(v, sky, buf, at); if (typeof f === "function") f(); return at[0]; };
const ref = views.map(v => { const buf = new Float32Array(1 << 15), at = new Int32Array(1); const n = paint(progs[0], v, buf, at); return buf.slice(0, n); });
for (const p of progs) { let differ = 0; views.forEach((v, i) => { const buf = new Float32Array(1 << 15), at = new Int32Array(1); const n = paint(p, v, buf, at);
    if (n !== ref[i].length) differ++; else for (let j = 0; j < n; j++) if (!Object.is(buf[j], ref[i][j])) { differ++; break; } }); p.differ = differ; }
// ---- timed: rounds of 2,000 frames, the storm's view (st 0.5) and the land's (st 0), each way in a block of its own
const time = (f, n) => { const t = performance.now(); for (let i = 0; i < n; i++) f(i); return (performance.now() - t) / n; };
const med = xs => xs.slice().sort((p, q) => p - q)[xs.length >> 1];
const out = { what: "Hazel's part of the sky as the page compiled it, with each cost taken out by hand, against the all-JavaScript sky's own computing (its canvas a stub); Node on the laptop, not a build of the page", node: process.version, views: views.length, scenes: {} };
for (const [scene, st, y] of [["storm", 0.5, 60], ["land", 0, 109.5625]]) {
  const v0 = { w: 800, h: 450, s: 32, x: 606, y, storm: st, drift: 137.5 };
  const js = i => { page.SKYC.drift = 137.5 + i * 0.023; page.skyLayerJS(0, 32, 800, 450, 606, y, st); };
  const buf = new Float32Array(1 << 15), at = new Int32Array(1);
  const hz = p => i => { v0.drift = 137.5 + i * 0.023; paint(p, v0, buf, at); };
  const res = { js: [] }; for (const p of progs) res[p.name] = [];
  for (let w = 0; w < 3; w++) { time(js, 500); for (const p of progs) time(hz(p), 500); }
  for (let r = 0; r < 9; r++) res.js.push(time(js, 2000));
  for (const p of progs) for (let r = 0; r < 9; r++) res[p.name].push(time(hz(p), 2000));
  const j = med(res.js);
  out.scenes[scene] = { jsMs: +j.toFixed(5), variants: progs.map(p => ({ name: p.name, ms: +med(res[p.name]).toFixed(5), x: +(med(res[p.name]) / j).toFixed(2), differ: p.differ })) };
  console.log(`${scene}: the all-JavaScript sky's own computing ${(j * 1000).toFixed(1)} µs a frame`);
  for (const p of out.scenes[scene].variants) console.log(`  ${p.name}: ${(p.ms * 1000).toFixed(1)} µs, ${p.x}x (buffers differing from the page's compiled one: ${p.differ} of ${views.length} views)`);
}
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
