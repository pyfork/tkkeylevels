#!/usr/bin/env python3
"""Story pairing commands. Run from the repository root: python3 scripts/stories.py find <id>"""
import os
import re
import subprocess
import sys
from pathlib import Path


def folder(env, key):
    # shortcut: an unset folder in git config reads as empty; fine, both are required
    return os.environ.get(env) or subprocess.run(
        ["git", "config", "--get", key], capture_output=True, text=True).stdout.strip()


def find(story_id):
    roots = [folder("STORIES_ROOT", "stories.root"), folder("STORIES_ACCEPTED", "stories.accepted")]
    if not all(roots):
        print("stories.root and stories.accepted must be set (git config or STORIES_ROOT, STORIES_ACCEPTED)", file=sys.stderr)
        return 2
    hits = sorted(str(p) for r in roots for p in Path(r).rglob("*.md")
                  if story_id in re.split(r"[-.]", p.name))
    for h in hits:
        print(h)
    if not hits:
        print(f"no file for story {story_id}", file=sys.stderr)
    return 0 if hits else 1


def main(argv):
    if len(argv) == 3 and argv[1] == "find":
        return find(argv[2])
    print("usage: stories.py find <id>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
