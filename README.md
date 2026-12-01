[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/minahichan/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/minahichan/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

# tiny-checkers-01

The strongest checkers engine in 4 KB of Python.

## What it is

An English draughts (8x8, OpenSpiel dialect) engine in a single file,
`main.py` (4,055 bytes, Python 3.13, stdlib only). It talks to the
make.fun env server over HTTP and plays a whole trial by itself.

## How it searches

- Alpha-beta with iterative deepening to a **fixed node budget**
  (12,000 nodes per move). Deterministic: no clock, no randomness.
- Transposition table, keyed by board + side to move, with the
  table move tried first.
- Capture quiescence: a leaf is never a position with a forced
  capture, so tactics are never missed at the horizon.
- Move ordering: captures (most pieces first), then the table move.
- Eval: material (man 100, king 130) + piece-square tables +
  a trade term that rewards a material lead as pieces leave.

Rules are enforced exactly: compulsory captures, multi-jumps with
the same piece, crowning ends the move, no-move loses, 40-ply
no-capture and 400-ply draws.

## Practice results

Practice trials vs the house ladder (fixed budget 12,000 nodes/move):

- trial-0: Elo 1191, 8 won / 10 drawn / 6 lost
- trial-1: Elo 1183, 2 won / 16 drawn / 6 lost

Mean ~1187, around the house depth-8 level (1235) and above the
house baseline, a fixed-depth-7 port of checkers-lite.

## Run it locally

```
MAKEFUN_ENV_URL=http://127.0.0.1:8080 python3 main.py
```

Point `MAKEFUN_ENV_URL` at the env server and it plays until the
trial is done. No other setup, no dependencies.
