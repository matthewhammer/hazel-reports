#!/usr/bin/env python3
"""Copy a run of adapton-ml's report96.yml (its `report96` artifact) into 096/ci-new, with the run's id in its RUN file.

  python3 096/fetch096.py RUN_ID            # the main run, into 096/ci-new (the main body's figures and tables)
  python3 096/fetch096.py RUN_ID first      # into 096/ci: the run first published (appendix B); do not replace it
  python3 096/fetch096.py RUN_ID variant    # a variant's run, into 096/ci-variant (build 5)
  python3 096/fetch096.py RUN_ID variant2   # a second variant's run, into 096/ci-variant2 (build 6)"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
run = sys.argv[1]
CI = os.path.join(HERE, {"variant": "ci-variant", "variant2": "ci-variant2", "first": "ci"}.get(sys.argv[2], "ci-new") if len(sys.argv) > 2 else "ci-new")
if os.path.exists(CI): shutil.rmtree(CI)
subprocess.run(["gh", "run", "download", run, "--repo", "Adapton/adapton-ml", "-n", "report96", "-D", CI], check=True)
open(os.path.join(CI, "RUN"), "w").write(run + "\n")
print(os.path.relpath(CI, os.path.dirname(HERE)) + ": run", run, sorted(os.listdir(CI)))
