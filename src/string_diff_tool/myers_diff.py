"""A text diff tool - built from scratch - implements Myers' diff
algorithm to find the minimal sequence of line insertions and
deletions that transforms one list of lines into another, which is
the same algorithmic approach behind tools like `diff` and `git diff`.

## Why the algorithm searches for the shortest edit script, not
just any sequence of inserts/deletes

Any two sequences can trivially be turned into each other by
deleting everything from the first and inserting everything from
the second - but that's a useless diff that shows no similarity at
all. Myers' algorithm instead finds the sequence with the fewest
total insert/delete operations, which is exactly what makes a diff
*useful*: it surfaces only the lines that genuinely differ and
keeps everything identical marked as unchanged.

## Why the search tracks the furthest-reaching point on each
diagonal, one edit-distance at a time

Every possible edit script corresponds to a path through a grid
where one axis is "how far through `a`" and the other is "how far
through `b`." A `D`-length edit script reaches some point on
"diagonal" `k = x - y` after exactly `D` non-diagonal (insert or
delete) moves. The algorithm tries every `D` starting from 0: for
each diagonal reachable at that `D`, it advances as far as possible
for free along any run of matching lines (a "snake"), and records
the furthest `x` reached. The first `D` where diagonal `k = len(a)
- len(b)` reaches `x = len(a)` is the true shortest edit distance -
by construction, no shorter script could possibly exist, since
every smaller `D` was tried and failed to reach the end.

## Why every step's full V array is kept, not just the latest one

Finding the shortest distance only says *how many* edits are
needed, not *which* ones - reconstructing the actual edit script
means retracing the path backward from the end. `diff` keeps every
intermediate `D`'s snapshot of furthest-reached positions
specifically so `_backtrack` can walk back through them step by
step, recovering exactly which moves (and which free diagonal
slides) made up the optimal path.
"""

from __future__ import annotations

__all__ = ["diff"]


def _shortest_edit(a, b):
    n, m = len(a), len(b)
    max_d = n + m
    v = {1: 0}
    trace = []

    for d in range(max_d + 1):
        trace.append(dict(v))
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):
                x = v.get(k + 1, 0)
            else:
                x = v.get(k - 1, 0) + 1
            y = x - k

            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1

            v[k] = x

            if x >= n and y >= m:
                return d, trace

    return max_d, trace


def _backtrack(a, b, d, trace):
    n, m = len(a), len(b)
    x, y = n, m
    path = []

    for depth in range(d, 0, -1):
        v = trace[depth]
        k = x - y

        if k == -depth or (k != depth and v.get(k - 1, -1) < v.get(k + 1, -1)):
            prev_k = k + 1
        else:
            prev_k = k - 1

        prev_x = v.get(prev_k, 0)
        prev_y = prev_x - prev_k

        while x > prev_x and y > prev_y:
            path.append(("equal", x - 1, y - 1))
            x -= 1
            y -= 1

        if x == prev_x:
            path.append(("insert", None, prev_y))
        else:
            path.append(("delete", prev_x, None))

        x, y = prev_x, prev_y

    while x > 0 and y > 0:
        path.append(("equal", x - 1, y - 1))
        x -= 1
        y -= 1

    path.reverse()
    return path


def diff(a, b):
    """Returns the minimal edit script transforming list `a` into
    list `b`, as a list of `(op, value)` tuples where `op` is
    `"equal"`, `"insert"`, or `"delete"`."""
    a = list(a)
    b = list(b)
    d, trace = _shortest_edit(a, b)
    path = _backtrack(a, b, d, trace)

    ops = []
    for op, a_index, b_index in path:
        if op == "equal":
            ops.append(("equal", a[a_index]))
        elif op == "delete":
            ops.append(("delete", a[a_index]))
        else:
            ops.append(("insert", b[b_index]))

    return ops
