"""Refresh data/review.json from mm, then run 105/build.sh to rebuild the guide."""
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

DATA = Path(__file__).resolve().parents[1] / "data"
sys.path.insert(0, str(DATA))
import stack


def snapshot(pr):
    text = subprocess.check_output(
        ["mm", "findings", str(pr)], text=True, env={**os.environ, "MM_AGENT": "codex"}
    )
    counts = re.search(r"total=(\d+) open=(\d+)", text)
    rows = [line.split("\t") for line in text.splitlines()
            if re.match(rf"^{pr}/F\d+\t", line)]
    active = [row for row in rows if row[2].startswith("open:")]
    fixed = sum(row[2].startswith("fixed:") for row in rows)
    dismissed = sum(row[2].startswith("dismissed") for row in rows)
    if (not counts or (len(rows), len(active)) != tuple(map(int, counts.groups()))
            or len(rows) != fixed + dismissed + len(active)):
        raise ValueError(f"Check the mm output format for PR {pr}")
    return dict(total=len(rows), fixed=fixed, dismissed=dismissed, open=len(active),
                bugs=sum(row[1] == "bug" for row in active),
                regressions=sum(row[1] == "regression" for row in active),
                pending=sum("not checked yet" in row[2] for row in active),
                ids=[row[0] for row in active])


if __name__ == "__main__":
    reviews = {str(p["pr"]): snapshot(p["pr"]) for p in stack.PARTS}
    prs = json.loads(subprocess.check_output([
        "gh", "pr", "list", "--repo", "hazelgrove/hazel", "--author", "@me",
        "--limit", "100", "--json", "number,headRefOid"
    ], text=True))
    for pr in prs:
        if str(pr["number"]) in reviews:
            reviews[str(pr["number"])]["head"] = pr["headRefOid"]
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")
    (DATA / "review.json").write_text(json.dumps(dict(as_of=now, reviews=reviews), indent=2) + "\n")
