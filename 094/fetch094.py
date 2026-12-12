#!/usr/bin/env python3
"""Fetch one size's Rust runs into 094/n<N>: python3 094/fetch094.py N FULL_RUN_ID [KSWEEP_RUN_ID]"""
import glob, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
n, full = sys.argv[1], sys.argv[2]; ks = sys.argv[3] if len(sys.argv) > 3 else None
dst = os.path.join(HERE, f"n{n}")
def get(run):
    t = tempfile.mkdtemp()
    subprocess.run(["gh", "run", "download", run, "--repo", "Adapton/adapton-rs", "--dir", t], check=True)
    return next(os.path.dirname(p) for p in glob.glob(os.path.join(t, "*", "data", "run.json")))
d = get(full)
os.makedirs(os.path.join(dst, "data"), exist_ok=True)
for f in glob.glob(os.path.join(d, "report92-*.jsonl")): shutil.copy(f, os.path.join(dst, "data"))
meta = json.load(open(os.path.join(d, "run.json")))
json.dump({"run": full, "sha": meta["sha"], "machine": meta.get("machine", ""), "n": int(n)}, open(os.path.join(dst, "data", "runs.json"), "w"), indent=1)
shutil.copy(os.path.join(d, "listing.rs"), os.path.join(HERE, "data", "listing.rs")) if os.path.exists(os.path.join(d, "listing.rs")) else None
if os.path.exists(os.path.join(os.path.dirname(d), "code.html")): shutil.copy(os.path.join(os.path.dirname(d), "code.html"), os.path.join(HERE, "code.html"))
if ks:
    k = get(ks); os.makedirs(os.path.join(dst, "ksweep"), exist_ok=True)
    for f in glob.glob(os.path.join(k, "report92-k*.jsonl")): shutil.copy(f, os.path.join(dst, "ksweep"))
print(f"n{n}:", sorted(os.listdir(os.path.join(dst, "data"))), sorted(os.listdir(os.path.join(dst, "ksweep"))) if os.path.exists(os.path.join(dst, "ksweep")) else "")
