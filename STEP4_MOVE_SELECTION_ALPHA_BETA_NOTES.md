Yep. This is **Step 4**, and it's really two upgrades to the search you just built:

1. Make the engine actually choose a **move**
2. Make the search dramatically faster with **alpha-beta pruning**

Let's break it down carefully.

# Step 4: Move Selection + Alpha-Beta Pruning
Your engine currently looks like:

```text
Board
  v
Evaluation
  v
Negamax
  v
"this position = +150"
```

But a chess engine can't play by saying:

> "I think this position is +150."

It needs to say:

> **"Play this move."**

So we're going to change:

```text
Position -> score
```

into:

```text
Position -> best move + score
```

Then we'll make the search faster.

---

# Part 1 - Return the Best Move

## 1. Why not modify `negamax()`?
Your current `negamax()` is doing an important job:

```text
negamax()
    v
explore position
    v
return best score
```

The recursive calls don't actually care **which move** produced that score.

For example:

```text
White
 v
Move A
 v
Black
 v
+200
```

The parent only needs to know:

```text
"Move A's resulting position is worth -200 to Black."
```

It doesn't need Black's chosen move.

So we'll leave `negamax()` responsible for **scores**.

Instead, we'll create:

```text
find_best_move()
```

This function sits at the very top.

---

## 2. Think of `find_best_move()` as the decision-maker
The architecture becomes:

```text
                    find_best_move()
                           |
                  "What should I play?"
                           |
              +------------+------------+
              v            v            v
            Move A       Move B       Move C
              |            |            |
           negamax      negamax      negamax
              |            |            |
            score        score        score
              +------------+------------+
                           v
                    choose highest
```

So `find_best_move()` is basically the **root of the search tree**.

---

## 3. Start with the variables
Inside `find_best_move()`:

```python
def find_best_move(board, depth):
    best_score = -float("inf")
    best_move = None
```

You already understand `best_score`.

It starts at negative infinity because **any real score will be better**.

`best_move` starts as:

```text
None
```

because we haven't found a move yet.

---

## 4. Loop through the legal moves
Just like your existing negamax:

```python
for move in board.legal_moves():
```

Then:

```python
board.push(move)
```

We've temporarily made that move.

---

## 5. Search the resulting position
Now:

```python
score = -negamax(board, depth - 1)
```

Again, the negative sign is important.

You just made your move.

Now it's your opponent's turn.

`negamax()` evaluates things from **their perspective**.

So you flip it:

```text
Opponent's score
       v
      -
       v
Your score
```

---

## 6. Undo the move
Immediately after searching:

```python
board.pop()
```

So your root loop has this pattern:

```text
PUSH
  v
SEARCH
  v
POP
```

Exactly like before.

---

## 7. Compare the score
Now:

```python
if score > best_score:
    best_score = score
    best_move = move
```

This means:

> "If this move is better than everything I've seen so far, remember it."

For example:

```text
Move A -> +100
Move B -> +300
Move C -> -50
```

The final result becomes:

```text
best_move  = Move B
best_score = +300
```

---

## 8. Return both
At the end:

```python
return best_move, best_score
```

Now your engine can actually say:

```text
Best move: e2e4
Score: +100
```

---

## 9. Your first version
Before alpha-beta, `find_best_move()` would look like:

```python
def find_best_move(board, depth):
    best_score = -float("inf")
    best_move = None

    for move in board.legal_moves():
        board.push(move)

        score = -negamax(board, depth - 1)

        board.pop()

        if score > best_score:
            best_score = score
            best_move = move

    return best_move, best_score
```

This is basically the root-level version of what `negamax()` was already doing.

---

# Part 2 - Why Search Is Slow
Now imagine you search depth 4.

Your engine might explore something roughly like:

```text
Position
|
|- Move 1
|  |- Response 1
|  |  |- Move 1
|  |  |- Move 2
|  |  \- Move 3
|  |
|  |- Response 2
|  \- Response 3
|
|- Move 2
|  |- Response 1
|  |- Response 2
|  \- Response 3
|
\- Move 3
   |- Response 1
   \- ...
```

Chess has a **huge branching factor**.

The deeper you search:

```text
depth 1 -> ~20 positions
depth 2 -> ~400
depth 3 -> ~8,000
depth 4 -> ~160,000
```

Those are rough estimates, not exact counts.

And you're evaluating **everything**.

That's wasteful.

---

# Part 3 - The Big Idea Behind Alpha-Beta
Imagine you're choosing between two moves.

You already found:

```text
Move A -> +500
```

So you currently know:

```text
"I can guarantee at least +500."
```

Now you're investigating Move B.

Halfway through Move B, you discover something terrible:

```text
Move B -> opponent can force -300
```

Do you need to investigate another 50,000 variations of Move B?

**No.**

You already know Move B is worse than Move A.

So you can stop.

That's **pruning**.

---

## 4. Alpha
`alpha` means:

> **The best score I already know I can guarantee.**

Imagine:

```text
alpha = +500
```

You have already found a move worth +500.

Anything that cannot beat +500 isn't useful to you.

---

## 5. Beta
`beta` represents the boundary beyond which the opponent would already have a better alternative.

You don't need to obsess over the wording yet.

The practical idea is:

```text
alpha = lower bound
beta  = upper bound
```

When the search proves:

```text
alpha >= beta
```

we can stop searching that branch.

That's called a:

> **beta cutoff**

---

## 6. The new function signature
Your old function:

```text
negamax(board, depth)
```

becomes:

```text
negamax(board, depth, alpha, beta)
```

And your root search starts with:

```python
alpha = -float("inf")
beta = float("inf")
```

Meaning:

```text
"We currently know nothing about the bounds."
```

---

## 7. The recursive call changes
Previously:

```python
score = -negamax(board, depth - 1)
```

Now:

```python
score = -negamax(
    board,
    depth - 1,
    -beta,
    -alpha
)
```

This looks strange at first.

But remember:

**negamax flips perspective.**

If the current player's window is:

```text
alpha -> beta
```

then from the opponent's perspective, the window becomes:

```text
-beta -> -alpha
```

That's why the signs flip.

---

## 8. Update alpha
After calculating the score:

```python
best = max(best, score)
alpha = max(alpha, best)
```

You can simplify this conceptually to:

```text
best score improves
        v
alpha improves
```

Because alpha represents the best thing you've found so far.

---

## 9. The cutoff
Then:

```python
if alpha >= beta:
    break
```

This is the actual pruning.

Imagine:

```text
alpha = +500
beta = +300
```

Now:

```text
alpha >= beta
```

is true.

We've already found something better than this branch can possibly provide.

So:

```text
break
```

and we stop exploring that branch.

---

# Part 4 - Add the Node Counter
This part is useful because otherwise you can't **see** the speedup.

We want to know:

```text
How many positions did the engine search?
```

The easiest first implementation is a global counter.

At the top of `search.py`:

```python
nodes = 0
```

Then inside `negamax()`:

```python
global nodes
nodes += 1
```

Every time `negamax()` is called:

```text
nodes += 1
```

So after searching:

```python
print(nodes)
```

you can see how much work the engine actually did.

---

# Part 5 - Your upgraded `search.py`
Putting everything together:

```python
import chess

from eval import evaluate

nodes = 0

def negamax(board, depth, alpha, beta):
    global nodes
    nodes += 1

    if depth == 0 or board.is_game_over():
        return evaluate(board) * (
            1 if board.turn == chess.WHITE else -1
        )

    best = -float("inf")

    for move in board.legal_moves():
        board.push(move)

        score = -negamax(
            board,
            depth - 1,
            -beta,
            -alpha
        )

        board.pop()

        best = max(best, score)
        alpha = max(alpha, best)

        if alpha >= beta:
            break

    return best

def find_best_move(board, depth):
    best_score = -float("inf")
    best_move = None

    alpha = -float("inf")
    beta = float("inf")

    for move in board.legal_moves():
        board.push(move)

        score = -negamax(
            board,
            depth - 1,
            -beta,
            -alpha
        )

        board.pop()

        if score > best_score:
            best_score = score
            best_move = move

        alpha = max(alpha, best_score)

    return best_move, best_score
```

Notice something subtle:

`find_best_move()` also updates `alpha`.

That's important because the root is participating in the same alpha-beta window.

---

# Part 6 - Test It
Create/update:

```text
test_search.py
```

```python
import search

from board import Board
from search import find_best_move

board = Board()

search.nodes = 0

best_move, best_score = find_best_move(board, 4)

print("Best move:", best_move)
print("Best score:", best_score)
print("Nodes searched:", search.nodes)
```

Run:

```bash
python test_search.py
```

You'll get something like:

```text
Best move: ...
Best score: ...
Nodes searched: ...
```

Don't worry if your exact move differs from an example.

Your evaluator currently only understands **material**, so opening moves that don't change material can have identical evaluations.

---

# Part 7 - Compare Before and After
This is the experiment the instructions are asking you to perform.

You want:

```text
Plain negamax
      v
Depth 4
      v
Node count

versus

Alpha-beta negamax
      v
Depth 4
      v
Node count
```

For example, conceptually:

```text
                 Depth 4

Plain search       150,000 nodes
Alpha-beta          30,000 nodes

                     v

                  80% fewer
```

Your actual numbers will depend on move ordering and the exact implementation.

The important thing is:

```text
Same position
Same depth
Same evaluation
Same best result
Fewer nodes
```

---

# Part 8 - A Very Important Test
Alpha-beta **must not change the mathematical result**.

So if your old search said:

```text
Move: e2e4
Score: 0
```

and your alpha-beta search says:

```text
Move: d2d4
Score: 0
```

that's potentially okay here because multiple moves may have the same score and your move ordering determines which tied move is encountered first.

But if you get:

```text
Before:
Score = +500

After:
Score = -300
```

something is wrong.

Alpha-beta isn't supposed to make the engine smarter.

It's supposed to make the **same search cheaper**.

Think:

```text
Normal search:
"I'll check everything."

Alpha-beta:
"I've already proven this branch can't matter.
Skip it."
```

---

# Part 9 - The Architecture Now
You're starting to get a real engine:

```text
                         CHESS ENGINE
                              |
                    +---------+---------+
                    |                   |
                 SEARCH             EVALUATION
                    |                   |
             +------+------+
             |             |
          Negamax      Alpha-Beta
             |
             |
       find_best_move()
             |
             v
          Best Move
             |
             v
           BOARD
             |
             v
       python-chess
```

And there's an important distinction now:

```text
evaluate()
    v
"What is this position worth?"

negamax()
    v
"What is the best score I can force?"

find_best_move()
    v
"Which move gives me that score?"
```

That's a very clean separation.

---

## Your checklist for this step
Don't move on until these work:

- `find_best_move(board, depth)` returns a move
- It also returns the score
- `negamax()` accepts `alpha` and `beta`
- Recursive calls use `-beta, -alpha`
- `alpha` is updated
- `alpha >= beta` causes a cutoff
- `nodes` counts recursive calls
- Depth-4 search works from the starting position
- Alpha-beta searches fewer nodes than plain negamax
- The score is unchanged between the two methods

And **don't worry yet if the engine's actual chess strength is terrible**. That's expected.

Right now you've built:

**legal chess -> material evaluation -> recursive thinking -> move selection -> pruning.**

The next major improvement will be making the search spend its time on the **most promising moves first**, because alpha-beta becomes dramatically more powerful when good moves are searched first.
