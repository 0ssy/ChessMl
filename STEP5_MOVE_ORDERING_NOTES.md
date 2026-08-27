# Step 5: Move Ordering (MVV-LVA)

This step improves alpha-beta performance by searching promising moves first.

## Sanity check before/after

Before adding ordering, compare against your existing alpha-beta result at the same depth.

Expected:
- Best **score** must stay the same.
- Best **move** may differ only if multiple moves are tied.
- Node count should go down (or at least not get worse).

---

## Goal

Alpha-beta cuts branches faster when good moves are searched early:

```text
good move early -> stronger alpha -> earlier cutoffs -> fewer nodes
```

If good moves are searched late, alpha-beta explores more before cutting.

---

## MVV-LVA heuristic

MVV-LVA = **Most Valuable Victim - Least Valuable Attacker**

Scoring formula:

```text
10 * victim_value - attacker_value
```

Higher score = search earlier.

Typical values:
- Pawn = 100
- Knight = 320
- Bishop = 330
- Rook = 500
- Queen = 900
- King = 0

---

## Required wrapper methods in `board.py`

To keep `search.py` decoupled from `python-chess` internals (`_board`), expose what search needs via [board.py](C:/Users/josep/Desktop/ChessMl/board.py):

- `is_capture(move)`
- `piece_at(square)`
- `is_en_passant(move)` (important edge case support)

Architecture:

```text
search.py -> Board wrapper -> python-chess
```

---

## `move_order_score(board, move)` in `search.py`

In [search.py](C:/Users/josep/Desktop/ChessMl/search.py):

- Quiet move => score `0`
- Capture => `10 * victim - attacker`
- En passant handled explicitly (captured pawn is not on `to_square`)

Important edge case:
- For en passant, `piece_at(move.to_square)` is not the victim.
- Use `is_en_passant(move)` and treat victim value as pawn.

---

## Sort in **both** places

Sort legal moves descending by `move_order_score` in:

1. `find_best_move()`
2. `negamax()`

Why both?
- Root-only ordering helps only first ply.
- Most work happens deeper in recursive `negamax()`.

---

## Current project changes for Step 5

Applied in this repository:

- [board.py](C:/Users/josep/Desktop/ChessMl/board.py)
  - Added `piece_at`, `is_capture`, `is_en_passant`
- [search.py](C:/Users/josep/Desktop/ChessMl/search.py)
  - Added `move_order_score`
  - Added move sorting in `find_best_move` and `negamax`
  - Imported `PIECE_VALUES` from eval module
- [eval.py](C:/Users/josep/Desktop/ChessMl/eval.py)
  - Standardized to `PIECE_VALUES`
  - Kept `PIECES_VALUES` alias for compatibility

---

## How to test this step

Run:

```powershell
python test_search.py
```

For your current run, you got:
- Best move: `g1h3`
- Best score: `0`
- Nodes searched: `1494`

This is valid for a material-only evaluator from the initial position.

To validate ordering impact:
1. Record current output with ordering enabled.
2. Temporarily disable sorting in both `find_best_move` and `negamax`.
3. Re-run `python test_search.py`.
4. Compare:
   - Score should remain the same.
   - Nodes should be higher without ordering.

---

## Why node reduction may be modest now

Your evaluator is currently material-only, so many moves tie at similar values.
As evaluation improves (king safety, activity, structure, etc.), move ordering usually has stronger impact.

---

## Key distinction

MVV-LVA is a **move-ordering heuristic**, not a final move-quality judgment.

It decides:
> "What should I search first?"

The full search decides:
> "What is actually best?"

