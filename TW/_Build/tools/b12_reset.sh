#!/bin/sh
# restore _Build/source to the committed state (before re-running run_b12_072.py)
cd "$(dirname "$0")/../../.." || exit 1
git checkout -- TW/_Build/source && git clean -fdq TW/_Build/source
git status --porcelain -- TW/_Build/source
