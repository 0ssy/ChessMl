# Step 8: Iterative Deepening

Step 8 adds "anytime" search behavior and better root move ordering.

## Why this step exists

Instead of one direct search to depth N:

```text
depth N only
```

iterative deepening does:

```text
depth 1 -> depth 2 -> ... -> depth N
```

This gives:
- a safe best move if time runs out
- better move ordering from prior depth results

---

## What was added in this project

In [search.py](C:/Users/josep/Desktop/ChessMl/search.py):

- `iterative_deepening(board, max_depth, time_limit_seconds=None)`
- Search timer helpers:
  - `_configure_search_timer(...)`
  - `_check_time_limit()`
  - `_clear_search_timer()`
- `SearchTimeout` exception to unwind cleanly on time limit
- `reset_search_state(clear_tt=False)` for repeatable runs

In [test_search.py](C:/Users/josep/Desktop/ChessMl/test_search.py):
- Added iterative deepening run and output summary

---

## Behavior

`iterative_deepening()` returns:

```text
(best_move, best_score, completed_depth)
```

So even if time expires during a deeper iteration, you keep the last completed result.

---

## Expected effect

- Better practical engine behavior under a clock.
- Stronger alpha-beta pruning due to improved move ordering across iterations.

