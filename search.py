import chess

from eval import PIECE_VALUES, evaluate

# global variable to count the number of nodes visited
nodes = 0


def move_order_score(board, move):
    if not board.is_capture(move):
        return 0

    attacker = board.piece_at(move.from_square)

    if board.is_en_passant(move):
        victim_value = PIECE_VALUES[chess.PAWN]
    else:
        victim = board.piece_at(move.to_square)
        if victim is None:
            return 0
        victim_value = PIECE_VALUES[victim.piece_type]

    if attacker is None:
        return 0

    attacker_value = PIECE_VALUES[attacker.piece_type]
    return 10 * victim_value - attacker_value


def negamax(board, depth, alpha, beta):
    global nodes
    nodes += 1
    if depth == 0 or board.is_game_over():
        return evaluate(board) * (1 if board.turn == chess.WHITE else -1)

    best = -float("inf")  # initialize the best score to negative infinity

    moves = list(board.legal_moves())
    moves.sort(key=lambda move: move_order_score(board, move), reverse=True)

    # loop through the legal moves
    for move in moves:
        board.push(move)  # make the move on the board
        score = -negamax(
            board, depth - 1, -beta, -alpha
        )  # recursively call negamax with the new board state and decreased depth
        board.pop()  # undo the move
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

    moves = list(board.legal_moves())
    moves.sort(key=lambda move: move_order_score(board, move), reverse=True)

    for move in moves:
        board.push(move)
        score = -negamax(board, depth - 1, -beta, -alpha)

        board.pop()
        if score > best_score:
            best_score = score
            best_move = move
        alpha = max(alpha, best_score)
        if alpha >= beta:
            break
    return best_move, best_score
