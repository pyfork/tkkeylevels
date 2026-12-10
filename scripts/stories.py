#!/usr/bin/env python3
"""Story pairing commands. Run from the repository root: python3 scripts/stories.py find <id> | owed | refresh"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def folder(env, key):
    # shortcut: an unset folder in git config reads as empty; fine, both are required
    return os.environ.get(env) or subprocess.run(
        ["git", "config", "--get", key], capture_output=True, text=True).stdout.strip()


NO_FOLDERS = "stories.root and stories.accepted must be set (git config or STORIES_ROOT, STORIES_ACCEPTED)"


def files_of(story_id, root):
    return sorted(str(p) for p in Path(root).rglob("*.md") if story_id in re.split(r"[-.]", p.name))


def folders():
    return [folder("STORIES_ROOT", "stories.root"), folder("STORIES_ACCEPTED", "stories.accepted")]


def find(story_id):
    roots = folders()
    if not all(roots):
        print(NO_FOLDERS, file=sys.stderr)
        return 2
    hits = [h for r in roots for h in files_of(story_id, r)]
    for h in hits:
        print(h)
    if not hits:
        print(f"no file for story {story_id}", file=sys.stderr)
    return 0 if hits else 1


def results_path():
    if os.environ.get("STORY_RESULTS"):
        return Path(os.environ["STORY_RESULTS"])
    common = subprocess.run(["git", "rev-parse", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    return Path(common) / "story-results.txt"


def owed():
    roots = folders()
    if not all(roots):
        print(NO_FOLDERS, file=sys.stderr)
        return 2
    try:
        passed = set(results_path().read_text().splitlines())
    except OSError:
        print("no saved review results; run: python3 scripts/stories.py refresh", file=sys.stderr)
        return 0
    # shortcut: a missing origin/main reads as no slice on main; fine until a repo has no remote
    log = subprocess.run(["git", "log", "origin/main", "--format=%B"], capture_output=True, text=True).stdout
    complete = {}  # story id -> every citing slice is on main with its checks passed
    for plan in sorted(Path("plans").glob("*-plan.md")):
        feature = plan.name[: -len("-plan.md")]
        for sec in re.split(r"(?m)^(?=## )", plan.read_text()):
            head = re.match(r"## Slice (\d+)\s*$", sec, re.M)
            cited = re.search(r"(?m)^- \*\*Story:\*\* ([a-z]\d\d)(?!\S)", sec)
            if not (head and cited):
                continue
            on_main = re.search(rf"(?m)^Position:\s+Slice {head[1]}\s+of\s+{re.escape(feature)}(?!\w)", log)
            checks = re.findall(r"LOCKED:\s*(\S+)", sec)
            ok = bool(on_main) and all(f"PASS {c}" in passed for c in checks)
            complete[cited[1]] = complete.get(cited[1], True) and ok
    for sid in sorted(complete):
        if complete[sid] and not files_of(sid, roots[1]):
            print(f"{sid} complete: promote it")
    return 0


def refresh():
    """Save the latest merged review's locked-check results; exit 3 and keep the old copy on any failure."""
    def run(*cmd):
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=True).stdout.strip()
        if not out and cmd[1:3] != ("run", "download"):
            raise ValueError("empty answer")
        return out
    try:
        subject = run("git", "log", "-1", "--format=%s", "origin/main")
        pr = re.search(r"\(#(\d+)\)$", subject)[1]
        sha = run("gh", "pr", "view", pr, "--json", "headRefOid", "--jq", ".headRefOid")
        rid = run("gh", "run", "list", "--commit", sha, "--workflow", "slice-review.yml", "--limit", "1",
                  "--json", "databaseId", "--jq", ".[0].databaseId")
        with tempfile.TemporaryDirectory() as d:
            run("gh", "run", "download", rid, "-n", "locked-check-results", "-D", f"{d}/out")
            got = Path(d, "out", "results.txt").read_bytes()
        if not re.search(rb"(?m)^(PASS|FAIL) \S", got):
            return 0  # a text-only review ran no locked check: keep what is saved
        dest = results_path()
        tmp = dest.with_name(dest.name + ".tmp")
        tmp.write_bytes(got)
        os.replace(tmp, dest)
    except Exception as e:  # any failure keeps the saved copy
        print(f"refresh failed, saved results kept: {type(e).__name__}", file=sys.stderr)
        return 3
    return 0


def main(argv):
    if len(argv) == 3 and argv[1] == "find":
        return find(argv[2])
    if len(argv) == 2 and argv[1] == "owed":
        return owed()
    if len(argv) == 2 and argv[1] == "refresh":
        return refresh()
    print("usage: stories.py find <id> | owed | refresh", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
