# string-diff-tool

A text diff tool - built entirely from scratch - implements Myers'
diff algorithm to find the minimal sequence of line insertions and
deletions that transforms one list of lines into another, the same
algorithmic approach behind tools like `diff` and `git diff`.

## Decisions worth knowing

- **The algorithm searches for the shortest edit script, not just
  any sequence of inserts/deletes**: trivially deleting everything
  from `a` and inserting everything from `b` is a valid but useless
  diff. Minimality is what makes a diff *useful* - it surfaces only
  the genuinely differing lines and keeps matching lines unchanged.
- **The search tracks the furthest-reaching point on each diagonal,
  one edit-distance at a time**: for each candidate edit-distance
  `D`, it advances for free through any run of matching lines (a
  "snake") and records the furthest position reached on each
  diagonal. The first `D` that reaches the end is provably the
  shortest possible, since every smaller `D` was tried and failed.
- **Every intermediate step's position snapshot is kept**:
  finding the shortest distance only says *how many* edits are
  needed - reconstructing *which* edits means walking back through
  every step's snapshot, which `_backtrack` does explicitly.
- A correctness note found while building this: Python's own
  `difflib.SequenceMatcher` is a convenient reference but is *not*
  guaranteed to produce a minimal edit script (it uses a different,
  heuristic matching strategy) - it was the wrong baseline to
  cross-check against. The actual correctness check here is an
  independent LCS-based dynamic-programming computation of the true
  minimal insert/delete edit distance, which this diff's edit count
  matches exactly across many random cases.

## Usage

```python
from string_diff_tool import diff

ops = diff(old_lines, new_lines)
for op, value in ops:
    prefix = {"equal": "  ", "delete": "- ", "insert": "+ "}[op]
    print(prefix + value)
```

## Tests

`pytest` (5 tests) plus an end-to-end demo: a small config-file
diff shown in unified-diff style, confirming a genuinely small
change produces a small edit script rather than a full rewrite.

- `test_random_cases_match_the_independent_minimal_edit_distance`
  is the strongest available correctness check - an independently
  written DP-based minimal edit distance (via LCS) is computed
  separately and compared against Myers' algorithm's edit count
  across many random sequences.

## Known limitations

- Operates on a flat list of hashable items (typically lines of
  text); it does not do character-level or word-level diffing
  within a line.
- Ties between an insert-first or delete-first path at the same
  edit distance are broken by a fixed preference rule, so a
  different but equally minimal edit script is possible for
  inputs with multiple optimal solutions.
