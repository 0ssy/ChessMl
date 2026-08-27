# Step 9: Transposition Table (TT)

Step 9 avoids re-searching identical positions reached through different move orders.

## Why this step exists

Without TT:

```text
position X reached twice -> search X twice
```

With TT:

```text
position X reached again -> reuse cached bound/score
```

---

## What was added in this project

### Board hashing support

In [board.py](C:/Users/josep/Desktop/ChessMl/board.py):
- `zobrist_hash()` wrapper using `chess.polyglot.zobrist_hash(...)`

### TT integration in search

In [search.py](C:/Users/josep/Desktop/ChessMl/search.py):

- `TTEntry` dataclass with:
  - `depth`
  - `score`
  - `flag` (`EXACT`, `LOWERBOUND`, `UPPERBOUND`)
  - `best_move`
- Global `transposition_table` dictionary
- TT lookup and bound tightening before expanding a node
- TT store after search with proper flag based on alpha-beta result
- Stored `best_move` reused as preferred move for ordering

---

## Flag meaning

- `EXACT`: true exact score
- `LOWERBOUND`: score is at least this value (typically fail-high / beta cutoff)
- `UPPERBOUND`: score is at most this value (typically fail-low)

These flags make TT safe with alpha-beta pruning.

---

## Expected effect

- Fewer repeated calculations.
- Lower node count at deeper searches.
- Better move ordering quality from cached best moves.

---

## Practical note

Use `reset_search_state(clear_tt=True)` when you want a cold-cache benchmark.
Use `clear_tt=False` when you want a warm-cache benchmark.

