#!/usr/bin/env python3
"""^report(75): a sky-frames run's artifact into the report's data: result.json as data/sky-frames.json (with the run, the commit and
the save's size added), the call check, the runner, the pictures as WebP (img/), and the profiles split by drivers/split_profiles.py.
  python3 drivers/stage_run.py <artifact folder> <run id> <commit> [first run id]"""
import json, os, subprocess, sys
ART, RUN, COMMIT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
FIRST = int(sys.argv[4]) if len(sys.argv) > 4 else None
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DATA = os.path.join(HERE, "data"); IMG = os.path.join(HERE, "img")
R = json.load(open(os.path.join(ART, "result.json")))
R["run"], R["commit"], R["firstRun"] = RUN, COMMIT, FIRST
R["saveKB"] = round(os.path.getsize(os.path.join(ART, "gnome-world-save.json")) / 1024)
json.dump(R, open(os.path.join(DATA, "sky-frames.json"), "w"), indent=1)
for f in ("sky-check.json", "machine.txt"):
    open(os.path.join(DATA, f), "w").write(open(os.path.join(ART, f)).read())
os.makedirs(IMG, exist_ok=True)
for f in sorted(os.listdir(os.path.join(ART, "pictures"))):
    if f.endswith(".png"):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", os.path.join(ART, "pictures", f), "-quality", "88", os.path.join(IMG, f[:-4] + ".webp")], check=True)
subprocess.run([sys.executable, os.path.join(HERE, "drivers", "split_profiles.py"), ART, os.path.join(DATA, "profile-split.json")], check=True)
print("staged run", RUN, "into", DATA)
