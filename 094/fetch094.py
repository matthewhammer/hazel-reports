#!/usr/bin/env python3
"""Fetch a whole report 94 sweep (Adapton/adapton-rs reports.yml, its report94 job: artifact report94-out) into a
directory of its own, 094/run-<RUN_ID>/, never over an earlier run's data:

    python3 094/fetch094.py RUN_ID

For each size that finished, 094/run-<RUN_ID>/n<N>/data holds the sweeps at the size's tuned levels (report92-k*.jsonl,
report92-min.jsonl, report92-mem.jsonl, runs.json) and 094/run-<RUN_ID>/n<N>/ksweep the K sweep. The run's own run.json,
listing.rs and code page are kept beside them. gen094.py reads the directory named by its NEW_RUN.

The data the report was first published with (adapton-rs c006a6409a, 0.1.1, four runs of report92.yml, fetched by this
script's first version, one size at a time) is in 094/first-published/ and is not touched by a fetch."""
import glob, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
run = sys.argv[1]
REPO = "Adapton/adapton-rs"
dst = os.path.join(HERE, f"run-{run}")
if os.path.exists(dst) and os.listdir(dst): sys.exit(f"{dst} already holds a fetch; move it aside first")
t = tempfile.mkdtemp()
subprocess.run(["gh", "run", "download", run, "--repo", REPO, "--name", "report94-out", "--dir", t], check=True)
info = json.loads(subprocess.run(["gh", "run", "view", run, "--repo", REPO, "--json", "headSha,createdAt"], capture_output=True, text=True, check=True).stdout)
os.makedirs(dst, exist_ok=True)
top = json.load(open(os.path.join(t, "run.json"))) if os.path.exists(os.path.join(t, "run.json")) else {}
json.dump({"run": run, "sha": info["headSha"], "created": info["createdAt"], **top}, open(os.path.join(dst, "run.json"), "w"), indent=1)
for d in sorted(glob.glob(os.path.join(t, "n*"))):
    n = os.path.basename(d)[1:]
    full = glob.glob(os.path.join(d, "data", "report92-*.jsonl")); ks = glob.glob(os.path.join(d, "ksweep", "data", "report92-k*.jsonl"))
    if ks:
        os.makedirs(os.path.join(dst, f"n{n}", "ksweep"), exist_ok=True)
        for f in ks: shutil.copy(f, os.path.join(dst, f"n{n}", "ksweep"))
    if full:
        os.makedirs(os.path.join(dst, f"n{n}", "data"), exist_ok=True)
        for f in full: shutil.copy(f, os.path.join(dst, f"n{n}", "data"))
        meta = json.load(open(os.path.join(d, "data", "run.json"))) if os.path.exists(os.path.join(d, "data", "run.json")) else {}
        json.dump({"run": run, "sha": meta.get("sha") or info["headSha"], "machine": meta.get("machine", ""), "n": int(n)},
                  open(os.path.join(dst, f"n{n}", "data", "runs.json"), "w"), indent=1)
        for name, src in (("listing.rs", os.path.join(d, "data", "listing.rs")), ("code.html", os.path.join(d, "code.html"))):
            if os.path.exists(src): shutil.copy(src, os.path.join(dst, name))
    print(f"n{n}: sweeps {sorted(os.path.basename(f) for f in full)}; K sweep {sorted(os.path.basename(f) for f in ks)}")
