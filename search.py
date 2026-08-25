import chess
from eval import evaluate

def negamax(board, depth):
    if depth == 0 or board.is_game_over():
        return evaluate(board) * (
            1 if board.turn == chess.WHITE else -1
        )

    best = -float("inf")  # initialize the best score to negative infinity
    # loop through the legal moves
    for move in board.legal_moves():
        board.push(move) #make the move on the board
        score = -negamax(board, depth - 1)  # recursively call negamax with the new board state and decreased depth
        board.pop()  # undo the move
        best = max(best, score)
    return best

