#!/usr/bin/env python3
"""Exact MST weight solver for the make.fun Minimum Spanning Tree Blitz.

Reads the single graph file in /input (first line ``n m``, then ``m`` lines
``u v w`` with 0-based vertices and ``0 <= w < 2**62``) and writes one line
to the matching file in /output: the exact total weight of a minimum
spanning tree, or -1 when the graph is not connected.

Design, tuned against the shapes the rules describe (dense graphs, many
repeated weights, long chains, stars, disconnected graphs, weights near
2**62 and answers past 2**63):

* Parsing is the dominant cost at 100k edges, so large inputs go through
  the stdlib JSON C scanner: the format guarantees plain decimal integers
  separated by single spaces and LF, so translating both separators to
  commas turns the file into a JSON array whose integers the C scanner
  reads exactly (arbitrary precision, no float anywhere).  Small inputs
  use ``map(int, data.split())`` and skip the json import entirely.
* The flat integer list is split into three strided columns (endpoints
  and weights) with C-level slicing; no per-edge tuples are ever built.
* Edge order: when every weight is tiny (the repeated-weight shape) a
  single pass drops edge indices into per-weight buckets; otherwise
  ``sorted(range(m), key=weights.__getitem__)`` orders indices while the
  columns stay put, so the sort moves small ints, not edge records.
* Kruskal with iterative path-halving union-find and union by size: a
  50k-vertex chain cannot hit the recursion limit, loops and repeated
  edges are rejected by the same-component test, weight 0 is ordinary,
  and the running total is a Python big integer, exact past 2**63.
  The scan stops the moment the tree closes; if the edges run out
  first, the graph is disconnected and the answer is -1.
"""

import os
import sys

# bytes.translate table: space and LF both become the JSON separator.
_TO_COMMA = bytes.maketrans(b" \n", b",,")


def parse(data):
    """Return (n, m, us, vs, ws) for one graph file's bytes."""
    if len(data) > 65536:
        # Large input: the JSON C scanner beats map(int, split) by about
        # 2x on 19-digit weights.  The trailing separator becomes a
        # comma, so a final 0 closes the array; it lands past the last
        # weight column entry and is sliced away below.
        import json

        nums = json.loads(b"[" + data.translate(_TO_COMMA) + b"0]")
    else:
        nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    # Strided columns; each slice is capped at m so the JSON sentinel
    # (and any stray tail) can never leak in as a phantom edge.
    us = nums[2:2 + 3 * m:3]
    vs = nums[3:3 + 3 * m:3]
    ws = nums[4:4 + 3 * m:3]
    return n, m, us, vs, ws


def edge_order(ws, m):
    """Edge indices in nondecreasing weight order."""
    wmax = max(ws)
    if wmax <= 16:
        # Few distinct weights: one bucketing pass, no comparisons.
        buckets = [[] for _ in range(wmax + 1)]
        for i, w in enumerate(ws):
            buckets[w].append(i)
        order = []
        extend = order.extend
        for bucket in buckets:
            extend(bucket)
        return order
    return sorted(range(m), key=ws.__getitem__)


def solve(data):
    n, m, us, vs, ws = parse(data)
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for i in edge_order(ws, m):
        # Find both roots with path halving, inlined: this loop is the
        # hot path, so it avoids function calls and tuple unpacking.
        ra = us[i]
        while parent[ra] != ra:
            parent[ra] = parent[parent[ra]]
            ra = parent[ra]
        rb = vs[i]
        while parent[rb] != rb:
            parent[rb] = parent[parent[rb]]
            rb = parent[rb]
        if ra == rb:
            continue
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        total += ws[i]
        taken += 1
        if taken == need:
            return total
    return -1


def main():
    if len(sys.argv) > 2:
        src, dst = sys.argv[1], sys.argv[2]
    else:
        names = sorted(os.listdir("/input"))
        src = os.path.join("/input", names[0])
        stem = names[0].rsplit(".", 1)[0]
        dst = os.path.join("/output", stem + ".out")
    with open(src, "rb") as fh:
        data = fh.read()
    answer = solve(data)
    with open(dst, "w") as fh:
        fh.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
