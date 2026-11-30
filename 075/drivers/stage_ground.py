#!/usr/bin/env python3
"""^report(75) part two: a ground-frames run's artifact into the report's data: result.json as data/ground-frames.json (with the run,
the commit, the save's size and the run before it that failed added), the call check as data/ground-check.json, the pictures as
WebP (img/ground-*.webp, the ground alone; img/gframe-*.webp, whole frames, apart from the sky's frame-*.webp).
  python3 drivers/stage_ground.py <artifact folder> <run id> <commit> [failed run id]"""
import json, os, subprocess, sys
ART, RUN, COMMIT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
FAILED = int(sys.argv[4]) if len(sys.argv) > 4 else None
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DATA = os.path.join(HERE, "data"); IMG = os.path.join(HERE, "img")
R = json.load(open(os.path.join(ART, "result.json")))
R["run"], R["commit"], R["failedRun"] = RUN, COMMIT, FAILED
R["saveKB"] = round(os.path.getsize(os.path.join(ART, "gnome-world-save.json")) / 1024)
R["machine"] = open(os.path.join(ART, "machine.txt")).read().split("\n")
json.dump(R, open(os.path.join(DATA, "ground-frames.json"), "w"), indent=1)
open(os.path.join(DATA, "ground-check.json"), "w").write(open(os.path.join(ART, "ground-check.json")).read())
os.makedirs(IMG, exist_ok=True)
for f in sorted(os.listdir(os.path.join(ART, "pictures"))):
    if f.endswith(".png"):
        out = ("g" + f if f.startswith("frame-") else f)[:-4] + ".webp"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", os.path.join(ART, "pictures", f), "-quality", "88", os.path.join(IMG, out)], check=True)
print("staged ground run", RUN, "into", DATA)
