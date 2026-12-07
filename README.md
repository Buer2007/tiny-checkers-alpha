# tiny-checkers-alpha

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Buer2007/tiny-checkers-alpha/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Buer2007/tiny-checkers-alpha/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A deterministic alpha-beta checkers engine with a transposition-aware search that fits the 4 KB cap. It plays the compulsory-capture
rules of English draughts, searches to a fixed node budget with iterative deepening over a fixed node budget, and derives every
move from the position alone — no wall clock, no randomness — so the grader's two executions match
byte for byte. Local grading on the published practice set produced competitive results against the
house ladder's depth-8 and odds levels. The source is stored LZMA-compressed inside `main.py` and unpacked at startup.

## Run it

```sh
# main.py reads the env from MAKEFUN_ENV_URL and plays the full gauntlet.
python3.13 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=d5a50dzy&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
