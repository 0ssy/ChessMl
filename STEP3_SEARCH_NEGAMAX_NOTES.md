i just did my first search algorithm

Absolutely. This is the point where your engine goes from **"I can judge a position"** to **"I can think ahead."**

Let's break it down carefully like the previous step.

# Step 3: Search - Negamax

## 1. What problem are we solving?
Your evaluator currently does this:

```text
Position -> evaluate -> score
```

For example:

```text
White has an extra queen
        ->
     +900
```

But it only sees **right now**.

Imagine:

```text
White moves knight to d4
        ->
evaluate()
        ->
Looks good
```

But Black might have:

```text
Black captures knight
```

Your evaluator doesn't know that unless we **look ahead**.

That's what search does.

---

## 2. Search means looking into the future
Imagine the current position:

```text
Current position
       |
       |- Move A
       |    \- Black response
       |
       |- Move B
       |    \- Black response
       |
       \- Move C
            \- Black response
```

The engine explores these possibilities and asks:

> "If I make this move, what is my opponent going to do?"

Then:

> "After they respond, what can I do?"

And so on.

That's the beginning of **game-tree search**.

---

## 3. What does depth mean?
Depth simply tells us **how far we're looking ahead**.

### Depth 0
Don't search.

Just evaluate the current position:

```text
Position
   v
evaluate()
```

### Depth 1
Look at one move:

```text
Current position
      v
   My move
      v
 evaluate
```

### Depth 2
Look at:

```text
Current position
      v
   My move
      v
Opponent move
      v
 evaluate
```

### Depth 3

```text
Current
   v
My move
   v
Opponent move
   v
My move
   v
evaluate
```

So depth is essentially your engine's **look-ahead horizon**.

---

## 4. Minimax
The original idea is called **minimax**.

White wants:

```text
MAXIMUM score
```

Black wants:

```text
MINIMUM score
```

Because your evaluator is White-relative:

```text
+900 -> good for White
-900 -> good for Black
```

So White tries to maximize:

```text
+900 > +500 > 0 > -500
```

Black tries to minimize:

```text
-900 < -500 < 0 < +500
```

---

## 5. Why negamax?
Writing minimax directly means you need something like:

```python
if white:
    maximize
else:
    minimize
```

That's perfectly valid.

But there's a beautiful simplification.

Instead of saying:

> White maximizes and Black minimizes

we say:

> **Whoever's turn it is always maximizes from their own perspective.**

That's **negamax**.

---

## 6. The perspective flip
This is the most important concept in this step.

Your evaluator says:

```text
+500
```

That means:

> White is up approximately 5 pawns.

But suppose it's Black's turn.

From Black's perspective, the same position is:

```text
-500
```

Because what's good for White is bad for Black.

So:

```text
White perspective       Black perspective
      +500                    -500
```

That's why we do:

```python
evaluate(board) * (1 if board.turn == chess.WHITE else -1)
```

If it's White's turn:

```text
evaluate x +1
```

If it's Black's turn:

```text
evaluate x -1
```

---

## 7. The magic `-` in negamax
Now we get to the important line:

```python
score = -negamax(board, depth - 1)
```

Why negative?

Imagine it's White's turn.

White makes a move.

Now it's Black's turn.

Suppose Black's perspective says:

```text
+900
```

That means:

> "This position is excellent for Black."

From White's perspective, that's:

```text
-900
```

So:

```text
White score = -Black score
```

That's the entire trick.

Every time the turn changes:

```text
White -> Black
```

you flip the perspective:

```text
score = -score
```

Then you don't need separate MAX and MIN logic.

---

## 8. The recursive structure
Your function will essentially do this:

```text
negamax(position, depth)
        |
        |- Is depth 0?
        |      \- evaluate
        |
        |- Is game over?
        |      \- evaluate
        |
        \- Otherwise:
               |
               |- Try move 1
               |- Try move 2
               |- Try move 3
               |- ...
               |
               \- Keep the highest score
```

For each move:

```text
push
  v
search opponent's position
  v
negate their score
  v
pop
  v
compare with best
```

---

## 9. Start with the imports
Create:

```text
search.py
```

You'll need:

```python
import chess

from eval import evaluate
```

Why `chess`?

Because we're going to use:

```python
chess.WHITE
```

to determine whose perspective we're evaluating.

---

## 10. The base case
Start with the simplest part:

```python
def negamax(board, depth):
    if depth == 0 or board.is_game_over():
        return evaluate(board) * (
            1 if board.turn == chess.WHITE else -1
        )
```

This means:

> "If we've reached our search limit, stop looking ahead and ask the evaluator."

For example:

```text
depth = 0
    v
evaluate
    v
+300
```

If White is to move:

```text
+300 x 1
= +300
```

If Black is to move:

```text
+300 x -1
= -300
```

---

## 11. Create the initial best score
If we haven't reached depth 0, we're going to examine moves.

We need somewhere to store the best score we've found:

```python
best = -float("inf")
```

Think of this as:

```text
best = negative infinity
```

So literally **anything** we find will be better.

For example:

```text
best = -inf

move 1 -> -200
best = -200

move 2 -> +300
best = +300

move 3 -> +100
best remains +300
```

---

## 12. Loop through legal moves
Now:

```python
for move in board.legal_moves():
```

You're using the wrapper you built in Step 1.

That's important.

Your search doesn't care that `python-chess` is underneath.

---

## 13. Make the move
Inside the loop:

```python
board.push(move)
```

Now the board represents the position **after that move**.

And notice:

```text
Before:
White to move

push(move)

After:
Black to move
```

Perfect for negamax.

---

## 14. Search the resulting position
Now:

```python
score = -negamax(board, depth - 1)
```

There are two things happening.

### First:

```text
depth - 1
```

We've used one level of our search.

So:

```text
depth 2
 v
depth 1
 v
depth 0
```

### Second:

```text
-
```

We're changing perspective.

The recursive call evaluates the position from the **opponent's perspective**.

We negate it to get our perspective.

---

## 15. Undo the move
This is absolutely critical:

```python
board.pop()
```

Your search is using the same board object repeatedly.

So:

```text
push
 v
search
 v
pop
```

must happen for **every single move**.

Otherwise:

```text
Move A
  v
push
  v
search
  v
forgot pop X
  v
Move B gets searched from the wrong position
```

Your entire search tree becomes corrupted.

This is why we discussed the mutation design in Step 1.

---

## 16. Keep the highest score
After popping:

```python
best = max(best, score)
```

Remember:

> Negamax means the current player always wants the highest score from their perspective.

So:

```text
Move A -> +100
Move B -> +500
Move C -> -200

Best = +500
```

---

## 17. Return the result
After checking every legal move:

```python
return best
```

So the entire function becomes:

```python
import chess

from eval import evaluate

def negamax(board, depth):
    if depth == 0 or board.is_game_over():
        return evaluate(board) * (
            1 if board.turn == chess.WHITE else -1
        )

    best = -float("inf")

    for move in board.legal_moves():
        board.push(move)

        score = -negamax(board, depth - 1)

        board.pop()

        best = max(best, score)

    return best
```

That's your first actual **search algorithm**.

---

## 18. Let's trace depth 1
Suppose you're starting from:

```text
Starting position
White to move
```

Call:

```python
negamax(board, 1)
```

The engine does:

```text
                  Starting
                     |
          +----------+----------+
          v          v          v
        Nc3         Nf3        Nh3 ...
          |          |          |
       depth 0    depth 0    depth 0
          |          |          |
       evaluate    evaluate   evaluate
```

Then each result gets negated because the recursive call is from Black's perspective.

The engine picks the highest result.

---

## 19. Trace depth 2
Now:

```python
negamax(board, 2)
```

The tree becomes:

```text
                 Starting
                    |
          +---------+---------+
          v         v         v
         Nc3       Nf3       Nh3
          |         |         |
       Black      Black     Black
          |         |         |
       +--+--+   +--+--+   +--+--+
       v  v  v   v  v  v   v  v  v
      ... ...    ... ...    ... ...
          |         |         |
       depth 0   depth 0   depth 0
```

Now the engine can see:

```text
My move
   v
Opponent's response
   v
Evaluate
```

That's much more useful than simply evaluating the current position.

---

## 20. Your first test
Create:

```text
test_search.py
```

Start with:

```python
from board import Board
from search import negamax

board = Board()

print("Depth 1:", negamax(board, 1))
print("Depth 2:", negamax(board, 2))
```

Run:

```bash
python test_search.py
```

You should get valid integer scores.

Don't worry if they're both:

```text
0
```

or close to it from the starting position.

That's expected.

The starting position has symmetrical material, and your evaluator **only understands material right now**.

This is an important realization:

> **Search cannot discover positional knowledge that your evaluator doesn't contain.**

If every non-capturing move produces the same material score, search has very little to distinguish.

---

## 21. The tactical test is more important
This is where you'll see search actually doing something.

You want a position where:

```text
A piece is hanging
```

For example:

```text
White can capture a queen
```

At depth 1, the engine can see:

```text
White move
   v
Queen captured
   v
evaluate
   v
+900
```

So depth 1 should already find that if the queen can be captured immediately.

The more interesting test is:

```text
White move
    v
Black responds
    v
White captures hanging piece
```

That's where depth 2 starts showing its value.

---

## 22. One thing I want you to watch carefully
When you're debugging this, print the board around your search if necessary.

The most dangerous bug is:

```text
board.push(move)

score = -negamax(...)

# forgot:
board.pop()
```

You **must** have:

```python
board.push(move)
score = -negamax(board, depth - 1)
board.pop()
```

Think of it as a sacred pattern:

```text
PUSH
SEARCH
POP
```

Every recursive branch follows that pattern.

---

## 23. Where you are now
Your engine architecture is becoming:

```text
                    CHESS ENGINE
                         |
          +--------------+--------------+
          |                             |
       SEARCH                       EVALUATION
          |                             |
      Negamax                       Material
          |                             |
          +--------------+--------------+
                         |
                       BOARD
                         |
                   python-chess
```

And eventually, we'll evolve this into:

```text
                    CHESS ENGINE
                         |
                     SEARCH
                         |
                +--------+--------+
                |                 |
             Evaluation        Move ordering
                |                 |
        +-------+-------+         |
        |               |         |
     Classical          NN       ...
     evaluation
```

But **don't add any of that yet**.

For this step, your goal is simply:

**`negamax(board, depth)` -> returns the best achievable score from the current player's perspective.**

Get that working at depth **1 and 2**, then test it on a tactical position. Once that passes, you've officially built the first version of your engine's **thinking mechanism**.
