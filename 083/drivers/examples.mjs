// ^report(83): each form's example compiled by hazel-jit (Hazel.jitProgramSaved), one program each; writes 083/data/examples.json:
// for each form, the Hazel and the JavaScript hazel-jit wrote for the definition named. Run with the library that built Gnome world's parts.
//   node --stack-size=984 083/drivers/examples.mjs <hazel-lib.js>
import fs from "node:fs"; import { createRequire } from "node:module"; const require = createRequire(import.meta.url);
globalThis.window = globalThis; globalThis.self = globalThis; require(fs.realpathSync(process.argv[2]));
const H = globalThis.Hazel;
const PRE = `type Opq = (opq = Bool) in
type Ctx = Obj((fillStyle = String, globalAlpha = Float)) in
`;
const EX = [
 ["act", "both", `let both : (Obj(Opq), Obj(Opq)) -> Act(Float) = fun (a, b) ->
  let x <- field_or(a, "n", 0.) in let y <- field_or(b, "n", 0.) in pure((use Float in x + y))`],
 ["float", "zoom", `let zoom : Float -> Float = fun w -> use Float in float_max(1, float_min(2.2, w / 900))`],
 ["math", "minuteOf", `let minuteOf : Float -> Float = fun f -> use Float in floor(f / 60) - 60 * floor(f / 3600)`],
 ["host", "roundOf", `let roundOf : Float -> Act(Float) = fun x -> let m <- host("Math") in call(m, "round", x)`],
 ["call", "dot", `let dot : (Ctx, Float, Float) -> Act(()) = fun (c, x, y) ->
  let _ <- call(c, "beginPath", ()) in let _ <- call(c, "arc", (x, y, 3., 0., 7.)) in call(c, "fill", ())`],
 ["construct", "newMap", `let newMap : () -> Act(Obj(Opq)) = fun () -> let mc <- host("Map") in construct(mc, ())`],
 ["field", "fade", `let fade : Ctx -> Act(()) = fun c -> let a <- get(field(c, "globalAlpha")) in field(c, "globalAlpha") := (use Float in a * 0.5)`],
 ["field_or", "widthOf", `let widthOf : Obj(Opq) -> Act(Float) = fun m -> field_or(m, "width", 0.)`],
 ["defined", "hopping", `let hopping : Obj(Opq) -> Act(Bool) = fun b -> defined(b, "hop")`],
 ["obj", "spark", `let spark : (Obj(Opq), Float, Float) -> Act(()) = fun (ps, x, y) ->
  let _ <- call(ps, "push", obj((fire = true, x = x, y = y, col = "#fde047"))) in pure(())`],
 ["obj_with", "moved", `let moved : (Obj(Opq), String) -> Act(Obj(Opq)) = fun (here, to) -> obj_with(here, (level = to, away = 0.))`],
 ["callback", "onKey", `let onKey : (Obj(Opq), Obj(Opq)) -> Act(()) = fun (win, keys) ->
  call(win, "addEventListener", ("keydown", callback(fun e -> (let k <- field_or(e, "key", "") in let r <- host("Reflect") in let _ <- call(r, "set", (keys, k, true)) in pure(())))))`],
 ["try_act", "canDraw", `let canDraw : Obj(Opq) -> Act(Bool) = fun cv -> try_act((let _ <- call(cv, "getContext", "2d") in pure(true)), false)`],
 ["try_catch", "loaded", `let loaded : Obj(Opq) -> Act(String) = fun d -> try_catch(call(d, "load", ()), fun m -> pure("not loaded: " ++ m))`],
 ["try_finally", "drawn", `let drawn : Obj(Opq) -> Act(()) = fun c -> try_finally((let _ <- call(c, "save", ()) in call(c, "fill", ())), call(c, "restore", ()))`],
 ["each", "zero", `let zero : (Floats32, Float) -> Act(()) = fun (buf, n) -> each(0, int_of_float(n), fun i -> buf[i] := 0.)`],
 ["arrays", "put", `let put : (Floats32, Ints32, Float) -> Act(()) = fun (buf, at, a) -> let n <- at[0] in let _ <- (buf[n] := a) in at[0] := n + 1`],
 ["strings", "fpsLine", `let fpsLine : (Float, Float) -> String = fun (fps, ms) -> to_fixed(fps, 0) ++ " fps · " ++ js_string(ms) ++ " ms"`],
 ["js_number", "red", `let red : String -> Float = fun col -> js_number("0x" ++ string_sub(col, 1, 2))`],
];
const out = [];
for (const [form, name, src] of EX) {
  let r; try { r = H.jitProgramSaved({ preamble: PRE, modules: [{ name: "M", text: src }], tail: `(${name} = M.${name})` }); } catch (e) { out.push({ form, name, hazel: src, err: String(e && e.message || e) }); continue; }
  if (!r || !r.ok || !r.compiled || !r.saved) { out.push({ form, name, hazel: src, err: JSON.stringify(r && (r.errors || r.reason)).slice(0, 400) }); continue; }
  const js = r.saved.js, m = new RegExp(name + "\\$\\d+ = (let\\$\\d+)").exec(js); if (!m) { out.push({ form, name, hazel: src, err: "not found in the output" }); continue; }
  const st = js.indexOf(m[1] + " = ") + m[1].length + 3;
  out.push({ form, name, hazel: src, js: js.slice(st, m.index - 2) });
}
// (each builtin as the runtime defines it: its value in the runtime's text, up to the comma at its own depth)
const rt = H.jitProgramSaved({ preamble: PRE, modules: [{ name: "M", text: "let z : Float -> Float = fun x -> x" }], tail: "(z = M.z)" }).saved.runtime;
const defOf = b => { const m = new RegExp("[{,\\s]" + b + ": ").exec(rt); if (!m) return null; let i = m.index + m[0].length, d = 0, q = null;
  for (let j = i; j < rt.length; j++) { const c = rt[j]; if (q) { if (c === "\\") j++; else if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === "`") q = c; else if ("([{".includes(c)) d++; else if (")]}".includes(c)) { if (d === 0) return rt.slice(i, j).trim(); d--; } else if (c === "," && d === 0) return rt.slice(i, j).trim(); } return null; };
const BUILTINS = ["host", "construct", "defined", "field_or", "obj", "obj_with", "callback", "try_act", "try_catch", "try_finally", "js_string", "js_number", "to_fixed", "float_max", "float_min", "floor", "int_of_float", "string_sub"];
const builtins = Object.fromEntries(BUILTINS.map(b => [b, defOf(b)]));
const helpers = Object.fromEntries(["unit", "args", "run", "oob", "c2", "fn"].map(b => { const m = new RegExp("[ ,]" + b + "\\(").exec(rt); if (!m) return [b, null]; let i = m.index + 1, d = 0;
  for (let j = rt.indexOf("{", i); j < rt.length; j++) { if (rt[j] === "{") d++; else if (rt[j] === "}") { d--; if (d === 0) return [b, rt.slice(i, j + 1)]; } } return [b, null]; }));
fs.writeFileSync(new URL("../data/examples.json", import.meta.url), JSON.stringify({ build: H.build || "", made: new Date().toISOString(), examples: out, builtins, helpers }, null, 1));
for (const [k, v] of Object.entries({ ...builtins, ...helpers })) console.log(k.padEnd(13), v ? v.slice(0, 110) : "NOT FOUND");
for (const o of out) console.log(o.form.padEnd(11), o.err ? "ERROR " + o.err.slice(0, 200) : o.js.length + " chars");
