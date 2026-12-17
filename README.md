# Futoshiki Blitz Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Gading123-alt/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Gading123-alt/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fastest-inequality-grid solver for the make.fun Futoshiki Blitz bounty:
batches of Futoshiki puzzles (N = 4..8, up to 32 per file), solved in pure
Python 3.13 standard library.

## How it works

- Each cell's possible values are a bitmask domain.
- Queue-driven propagation: a cell reduced to one value removes it from its
  row and column; each inequality pushes bounds through empty cells (the
  larger cell must exceed the smaller cell's minimum, the smaller cell must
  stay below the larger cell's maximum), cascading along inequality chains.
- Branching picks the open cell with the fewest values left (MRV), breaking
  ties toward the cell in the most inequalities.
- If a puzzle's search tree explodes past a node budget, it restarts with
  singleton-consistency probing (every value of every open cell tried under
  propagation, contradictions ruled out) before searching again — easy
  puzzles never pay for probing.
- Input is parsed in one pass from the single file in `MAKEFUN_INPUT_DIR`
  (fallback `/input`); solved grids are written to `MAKEFUN_OUTPUT_DIR`
  (fallback `/output`) as `<id>.out`.

## Run

```sh
python3.13 -P -s main.py   # with MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR set
```

## License

MIT — see [LICENSE](LICENSE).
