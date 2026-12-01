# tiny-checkers-engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/ardanfthllh/tiny-checkers-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/ardanfthllh/tiny-checkers-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

Entry for make.fun's "The strongest checkers engine in 4 KB of Python" ($250): a checkers engine in at most 4,096 bytes of Python that plays up to 24 games a trial against the house ladder through the env at `MAKEFUN_ENV_URL`.

## How it works

`main.py` (Python 3.13 standard library only, no network except the env) is the whole engine: an 8x8 board, compulsory captures with multi-jumps, crowning that ends the move, and a negamax alpha-beta search with quiescence through forced captures. The search is iterative-deepened to a fixed node budget (16,000 nodes a move), never a clock, so a replay plays the same moves. Evaluation is material (man 100, king 200) plus piece-square terms for advancement, centralisation and the home rank.

## Run it

The engine talks to the env; it needs `MAKEFUN_ENV_URL` set:

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:8080 python3 main.py
```

---
