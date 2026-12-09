# 64-Maze Blitz: Fastest Python Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/KIM7667/maze64-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/KIM7667/maze64-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of up to 64 grid mazes (Python 3.13,
standard library only). For each maze it prints the minimum number of
4-directional steps from `S` to `E`, or `-1` if unreachable.

## Usage

Grading mode (what the bounty runs): read `/input/<id>.in`, write
`/output/<id>.out`. With no `/input` directory it falls back to stdin →
stdout, so the public sample check works:

```sh
python3 main.py < sample.txt
```

## How it is fast

Two engines, picked per maze by a cheap structural test — the share of open
cells with at least 3 open neighbours (counted with whole-grid bitset
masks):

- **Bitset BFS** (branchy mazes): the whole grid is one Python int, one bit
  per cell with a sentinel wall bit per row so shifts never wrap across
  rows. One BFS layer is a handful of big-int shifts/ORs/ANDs, all in C.
  A single-bit frontier is fast-forwarded by walking the unique corridor
  chain directly instead of paying a big-int layer per cell.
- **Flat deque BFS** (corridor-like mazes, branch share under 8%):
  serpentine and perfect mazes need thousands of BFS layers with a 1–2
  cell frontier, where per-layer big-int work loses; a deque visits each
  cell exactly once.

On the public practice test (40 mazes, ~212k cells) it runs in ~0.037 s
with Python 3.13 on this machine, versus ~0.071 s for a plain flat-grid
reference BFS measured the same way.
