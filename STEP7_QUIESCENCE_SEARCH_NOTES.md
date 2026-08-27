# Step 7: Quiescence Search

Step 7 addresses the **horizon effect** by extending tactical lines at depth 0.

## Why this step exists

Without quiescence:

```text
depth reaches 0 -> evaluate immediately
```

This can miss immediate recaptures/tactical swings right beyond the horizon.

---

## What was added in this project

In [search.py](C:/Users/josep/Desktop/ChessMl/search.py):

- `quiescence(board, alpha, beta)`
- `negamax()` now calls quiescence when `depth == 0`
- Capture-only expansion in quiescence using `_ordered_moves(..., captures_only=True)`
- Stand-pat logic:
  - compute static score
  - beta cutoff if stand-pat already fails high
  - otherwise search tactical captures

---

## Quiescence flow

```text
depth == 0
  -> stand_pat = static eval
  -> if stand_pat >= beta: cutoff
  -> alpha = max(alpha, stand_pat)
  -> search ordered captures only
  -> return best tactical bound
```

---

## Notes on correctness

- Terminal positions still return terminal scores (mate/draw handling via `_terminal_score`).
- Move ordering from Step 5 is reused to prioritize forcing captures.
- Node counter includes quiescence nodes too.

---

## Expected effect

- Fewer tactical blunders caused by stopping in unstable positions.
- Slightly larger tree at frontier, but stronger tactical reliability.

