#!/usr/bin/env python3
"""Fetch one run of report 95's measurements (the report95-out artifact: data and CI-made figures) into 095/ci:

  python3 095/fetch095.py RUN_ID                              # Adapton/report95's report.yml (the report's first data)
  python3 095/fetch095.py RUN_ID --repo Adapton/adapton-rs    # adapton-rs's reports.yml (tools/report95, today's crate)
  ... --out ci-v4                                             # into 095/ci-v4 instead, beside the report's first data

095/ci (the run first published) and 095/ci-rerun (the rerun of 2026-12-13) are the report's first data, kept for appendix B:
this script refuses to write over either once it exists."""
import glob, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
run = sys.argv[1]
repo = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv else "Adapton/report95"
dst_name = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "ci"
if dst_name in ("ci", "ci-rerun") and os.path.exists(os.path.join(HERE, dst_name)):
    raise SystemExit(f"095/{dst_name} is the report's first data (appendix B) and is never overwritten: pass --out NAME for a new run")
t = tempfile.mkdtemp()
subprocess.run(["gh", "run", "download", run, "--repo", repo, "--name", "report95-out", "--dir", t], check=True)
dst = os.path.join(HERE, sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "ci")
if os.path.basename(os.path.normpath(dst)) in ("ci", "ci-rerun") and os.path.exists(dst):
    raise SystemExit(f"{dst} is the report's first data (appendix B) and is never overwritten: pass --out NAME for a new run")
if os.path.dirname(os.path.abspath(dst)) != HERE: raise SystemExit("--out must name a folder directly under 095/")
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(t, dst)
open(os.path.join(dst, "RUN"), "w").write(run + "\n")
open(os.path.join(dst, "REPO"), "w").write(repo + "\n")
print(os.path.relpath(dst, os.path.dirname(HERE)) + ":", sorted(os.listdir(os.path.join(dst, "data"))), len(glob.glob(os.path.join(dst, "img", "*.svg"))), "figures")
