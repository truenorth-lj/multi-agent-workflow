#!/bin/sh
# Runs every test, split over a few processes. Use PYTHON=... to pick an interpreter.
cd "$(dirname "$0")" || exit 1
py=${PYTHON:-python3}
"$py" -c 'import unittest, test_board as t
for name in unittest.TestLoader().getTestCaseNames(t.BoardTest): print("test_board.BoardTest." + name)' |
  xargs -P 5 -n 7 "$py" -m unittest -q
