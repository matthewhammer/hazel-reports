#!/usr/bin/env python3
"""Fetch one run of report 95's measurements (the report95-out artifact: data and CI-made figures) into 095/ci:

  python3 095/fetch095.py RUN_ID                              # Adapton/report95's report.yml (the report's first data)
  python3 095/fetch095.py RUN_ID --repo Adapton/adapton-rs    # adapton-rs's reports.yml (tools/report95, today's crate)"""
import glob, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
run = sys.argv[1]
repo = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv else "Adapton/report95"
t = tempfile.mkdtemp()
subprocess.run(["gh", "run", "download", run, "--repo", repo, "--name", "report95-out", "--dir", t], check=True)
dst = os.path.join(HERE, "ci")
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(t, dst)
open(os.path.join(dst, "RUN"), "w").write(run + "\n")
open(os.path.join(dst, "REPO"), "w").write(repo + "\n")
print("095/ci:", sorted(os.listdir(os.path.join(dst, "data"))), len(glob.glob(os.path.join(dst, "img", "*.svg"))), "figures")
