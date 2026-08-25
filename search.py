import chess

from eval import evaluate

#global variable to count the number of nodes visited
nodes = 0

def negamax(board, depth, alpha, beta):
    global nodes
    nodes += 1
    if depth == 0 or board.is_game_over():
        return evaluate(board) * (
            1 if board.turn == chess.WHITE else -1
        )

    best = -float("inf")  # initialize the best score to negative infinity
    # loop through the legal moves
    for move in board.legal_moves():
        board.push(move) #make the move on the board
        score = -negamax(board, depth - 1, -beta, -alpha)  # recursively call negamax with the new board state and decreased depth
        board.pop()  # undo the move
        best = max(best, score)
        alpha = max(alpha, best)
        if alpha >= beta:
            break
    return best

def find_best_move(board,depth):
    best_score =-float("inf")
    best_move = None

    alpha = -float("inf")
    beta = float("inf")

    for move in board.legal_moves():
        board.push(move)
        score = -negamax(
            board, depth - 1, -beta, -alpha
        )

        board.pop()
        if score > best_score:
            best_score = score
            best_move = move
        alpha = max(alpha, best_score)
        if alpha >= beta:
            break
    return best_move, best_score

