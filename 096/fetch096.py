#!/usr/bin/env python3
"""Copy a run of adapton-ml's report96.yml (its `report96` artifact) into 096/ci, with the run's id in 096/ci/RUN.

  python3 096/fetch096.py RUN_ID"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CI = os.path.join(HERE, "ci")
run = sys.argv[1]
if os.path.exists(CI): shutil.rmtree(CI)
subprocess.run(["gh", "run", "download", run, "--repo", "Adapton/adapton-ml", "-n", "report96", "-D", CI], check=True)
open(os.path.join(CI, "RUN"), "w").write(run + "\n")
print("096/ci: run", run, sorted(os.listdir(CI)))
