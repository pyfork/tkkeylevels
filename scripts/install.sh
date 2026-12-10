#!/usr/bin/env bash
# Checks the machine has the runtime recorded in .github/guard-data/runtime.txt. Installs nothing.
# Run from the repository root: bash scripts/install.sh
want="$(sed -n 's/^RUNTIME=python //p' .github/guard-data/runtime.txt)"
found=none
command -v python3 > /dev/null && found="$(python3 --version | cut -d' ' -f2)"
case "$found" in
  "$want".*) echo "Install OK: python $found" ;;
  *) echo "Install FAILED: runtime record wants python $want, found $found" >&2; exit 1 ;;
esac
