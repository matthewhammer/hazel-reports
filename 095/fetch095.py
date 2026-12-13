#!/usr/bin/env python3
"""Fetch one run of Adapton/report95's measurements (its report.yml artifact: data and CI-made figures) into 095/ci:
python3 095/fetch095.py RUN_ID"""
import glob, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
run = sys.argv[1]
t = tempfile.mkdtemp()
subprocess.run(["gh", "run", "download", run, "--repo", "Adapton/report95", "--name", "report95-out", "--dir", t], check=True)
dst = os.path.join(HERE, "ci")
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(t, dst)
open(os.path.join(dst, "RUN"), "w").write(run + "\n")
print("095/ci:", sorted(os.listdir(os.path.join(dst, "data"))), len(glob.glob(os.path.join(dst, "img", "*.svg"))), "figures")
