#!/usr/bin/env python3
"""Republish an agenda report after a change (Matthew, 2026-10-19: agendas are public from now on).
  python3 tools/publish_agenda.py NNN ["what changed"]
Regenerates NNN/ from NNN/data/agenda.json (NNN/drivers/genNNN.py, then report_refs, link_prs, add_theme and
theme_variants), copies it into ~/matthewhammer.github.io/hazel/reports/NNN/, and commits and pushes
both repositories, committing only the agenda's own files. Its series card is added once, by hand, when the agenda
is first published."""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.expanduser("~/matthewhammer.github.io")
nnn = f"{int(sys.argv[1]):03d}"
what = sys.argv[2] if len(sys.argv) > 2 else "updated"
TRAILER = "\n\nCo-Authored-By: Claude <noreply@anthropic.com>"


def run(*cmd, cwd=ROOT):
    print("$", " ".join(cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


run("python3", f"{nnn}/drivers/gen{nnn}.py")
for tool in ("report_refs", "link_prs", "add_theme", "add_anchors", "add_syntax", "add_table_blocks", "add_highlights"):   # (add_syntax: 2026-11-30, every code listing coloured; add_highlights: 2026-11-27, Matthew's sentence highlights, every report from 066 on)
    run("python3", f"tools/{tool}.py", f"{nnn}/index.html")
run("python3", "tools/theme_variants.py", f"{nnn}/img/thumb.svg")

dest = os.path.join(SITE, "hazel", "reports", nnn)
if not os.path.isdir(dest):
    sys.exit(f"{dest} does not exist: publish the agenda the first time by hand (its series card, the Hazel page)")
run("git", "pull", "-q", "--rebase", cwd=SITE)
run("cp", "-r", f"{nnn}/index.html", f"{nnn}/img", f"{nnn}/data", f"{nnn}/drivers", dest + "/")
# the copy has no link-preview tags (the site's own tool writes them): put them back before committing (2026-11-04)
run("python3", "tools/og_previews.py", "hazel", cwd=SITE)
msg = f"^report({int(nnn)}), the agenda: {what}"
# Pushing this repository publishes every commit not yet pushed. Until 2026-11-04 drafts waited among them, so this
# pushed only when the agenda's commit was the only one; since then every report is published by default.
waiting = subprocess.run(["git", "rev-list", "--count", "origin/main..HEAD"], cwd=ROOT,
                         capture_output=True, text=True).stdout.strip()
for repo, path in ((ROOT, nnn), (SITE, f"hazel/reports/{nnn}")):
    run("git", "add", path, *(["hazel/reports/og.png"] if repo == SITE else []), cwd=repo)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=repo).returncode:
        run("git", "commit", "-q", "-m", msg + TRAILER, cwd=repo)
        if repo == SITE:
            run("git", "pull", "-q", "--rebase", cwd=SITE)
        # (until 2026-11-04 this refused to push the sources while other commits waited, since those were drafts Matthew had
        # not seen; since then every report is published as work in progress by default, so nothing waits: push them all)
        if repo == ROOT and waiting != "0":
            print(f"pushing {ROOT} with {waiting} other commit(s) that were waiting: every report is published by default now")
        run("git", "push", "-q", "origin", "HEAD", cwd=repo)
print(f"published: https://matthewhammer.org/hazel/reports/{nnn}/ (live after the Pages build, about 2 minutes)")
