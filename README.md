# Shortest Path Blitz solver

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/fynix39/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/fynix39/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the make.fun bounty
[Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6).

`main.py` (Python 3.13, standard library only) reads the single case in
`/input`, and writes one exact shortest-path answer per query to the
matching file in `/output` (`-1` when the target is unreachable).

How it stays fast:

- Queries are grouped by source, so each distinct source costs one
  search, not one search per query; a search stops as soon as every
  target asked from that source is settled.
- Edges are packed into single integers, and heap keys pack
  (distance, node) into one integer, so the inner loop moves plain
  ints instead of tuples.
- When every edge weight is small, Dial's circular bucket queue
  replaces the heap; when there are many sources, the distance array
  is reused and only touched nodes are reset; when there are very
  many queries, repeated pairs are deduplicated before searching.
- Distances are Python integers end to end, so answers past 2**53
  are exact.
