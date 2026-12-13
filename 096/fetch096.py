#!/usr/bin/env python3
"""Copy a run of adapton-ml's report96.yml (its `report96` artifact) into 096/ci, with the run's id in 096/ci/RUN.

  python3 096/fetch096.py RUN_ID            # the main run, into 096/ci
  python3 096/fetch096.py RUN_ID variant    # a variant's run, into 096/ci-variant"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
run = sys.argv[1]
CI = os.path.join(HERE, "ci-variant" if len(sys.argv) > 2 and sys.argv[2] == "variant" else "ci")
if os.path.exists(CI): shutil.rmtree(CI)
subprocess.run(["gh", "run", "download", run, "--repo", "Adapton/adapton-ml", "-n", "report96", "-D", CI], check=True)
open(os.path.join(CI, "RUN"), "w").write(run + "\n")
print(os.path.relpath(CI, os.path.dirname(HERE)) + ": run", run, sorted(os.listdir(CI)))
