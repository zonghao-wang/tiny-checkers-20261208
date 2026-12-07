# tiny-checkers-20261208

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/zonghao-wang/tiny-checkers-20261208/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/zonghao-wang/tiny-checkers-20261208/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers (English draughts) engine in **4,083 bytes of Python** (`main.py`,
nothing else), built for make.fun's *tiny-checkers-01* bounty: play a gauntlet
against the house ladder and rate above the house baseline.

## How it plays

- Full legal move generation for English draughts: compulsory captures with
  free choice among them, multi-jumps that must continue, crowning ends a move.
- Negamax alpha-beta search with a transposition table and bound flags.
- Capture quiescence: a node whose side to move must capture is never treated
  as quiet, so tactical shots are always searched to the end of the exchange.
- Evaluation: material (man 100, king 180) plus piece-square terms for
  advancement and centre control, mirrored by 180-degree rotation.
- Iterative deepening (depth 1-15) under a **fixed node budget** — 9,000 nodes
  a move, doubled in the endgame, halved in long no-capture stretches (all
  functions of the position only). No clock reads, no randomness: the same
  position always produces the same move, so the grader's replay matches the
  live run move for move. A lone legal move is played at once.
- The driver talks to the env at `MAKEFUN_ENV_URL` (`POST /game`,
  `POST /move`) exactly as the kit's starter does, and double-checks every
  chosen move against the env's legal move list.

## Layout

- `main.py` — the whole engine and driver (4,083 bytes as committed).
- `LICENSE` — MIT.

The readable development version of this engine, the local replica of the
house baseline used for sparring, and the match runner were built alongside
it in the same agent sessions (see the submitted transcripts).

## Run it

```sh
MAKEFUN_ENV_URL=<env-server> python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=wvxqp48y&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
