# Step 6: Piece-Square Tables + Game-Phase Blending

Step 6 upgrades evaluation from "material only" to "material + positional context."

## Why this step exists

Material-only evaluation treats these as equal:

```text
Knight on a1 == Knight on d4
```

But in practice, piece placement matters. PSTs add square-based bonuses/penalties.

---

## What was added in this project

In [eval.py](C:/Users/josep/Desktop/ChessMl/eval.py):

- `MG_PST`: middlegame PST values for all piece types
- `EG_PST`: endgame PST values for all piece types
  - king uses a dedicated endgame activity table
- `PHASE_WEIGHTS` + `MAX_PHASE` for game-phase computation
- `game_phase(board)` that returns a clamped value in `[0.0, 1.0]`
- Updated `evaluate(board)` to blend MG/EG PST scores:

```text
final = material + phase * mg_pst + (1 - phase) * eg_pst
```

---

## Important implementation details

### 1) Perspective handling

PSTs are defined from White's perspective.

For Black pieces, the square is mirrored with `chess.square_mirror(square)` before PST lookup so both sides use the same table orientation.

### 2) Phase model

Game phase is based on non-pawn material using:

- Queen = 4
- Rook = 2
- Bishop = 1
- Knight = 1

Formula:

```text
phase = current_phase / 24
```

clamped to `[0.0, 1.0]`.

### 3) Backward compatibility

`PIECE_VALUES` is now canonical. `PIECES_VALUES` remains as an alias to avoid breaking older imports.

---

## Expected effect

- More sensible positional scores.
- Better move tie-breaking in many equal-material positions.
- Better search guidance for later steps.

---

## Quick check

Run [test_eval.py](C:/Users/josep/Desktop/ChessMl/test_eval.py) and verify:
- no import/runtime errors
- score changes reflect position, not only captures

