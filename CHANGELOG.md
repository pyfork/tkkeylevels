# Changelog
- Added `scripts/install.sh`: checks the machine has the recorded runtime (repo-bootstrap, Slice 1).
- Added `scripts/stories.py find <id>`: prints every file of a story (story-pairing, Slice 1).
- Added `scripts/stories.py owed`: lists each complete story not yet promoted (story-pairing, Slice 2).
- Added `scripts/stories.py refresh`: saves the latest merged review's locked-check results (story-pairing, Slice 3).
- Added `scripts/stories.py gate`: refuses `gh pr create` while a promotion is owed (story-pairing, Slice 4).
