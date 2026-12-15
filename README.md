# makefun-mst-blitz-p264

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/linjiangyu52-coder/makefun-mst-blitz-p264/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/linjiangyu52-coder/makefun-mst-blitz-p264/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum-spanning-tree weight solver in one Python 3.13 file
(`main.py`, standard library only). It reads the single graph in
`/input/<id>.in` — first line `n m`, then `m` lines `u v w` with 0-based
vertices and `0 <= w < 2**62` — and writes one line to
`/output/<id>.out`: the exact MST total weight, or `-1` when the graph
is not connected.

How it stays fast at 50,000 vertices / 100,000 edges:

- Large inputs are parsed by the stdlib JSON C scanner (the guaranteed
  plain-decimal, single-space, LF format translates directly into a JSON
  array), which reads 19-digit weights exactly and roughly twice as
  fast as `map(int, data.split())`; small inputs use the latter and skip
  the import.
- The flat integer list becomes three strided columns (endpoints,
  weights) by C-level slicing — no per-edge tuples.
- Edge order comes from a single bucketing pass when every weight is
  tiny (the many-repeated-weights shape), else from an index sort keyed
  by the weight column, so the sort moves small ints, not edge records.
- Kruskal with iterative path-halving union-find and union by size:
  loops and repeated edges are rejected by the same-component test,
  weight 0 is ordinary, a long chain cannot hit the recursion limit,
  and the total is a Python big integer, exact past 2**63. The scan
  stops as soon as the tree closes.

Verified against all 7 public kit examples (including the 17,600-vertex
practice case) and against an independent Prim reference on 300 random
small graphs with loops, repeated edges, zero weights and weights near
2**62.

## Run it

```sh
python3 main.py            # reads /input/<id>.in, writes /output/<id>.out
python3 main.py in.txt out.txt   # explicit paths, for local testing
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
