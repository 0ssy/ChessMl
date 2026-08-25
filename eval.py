import chess

PIECES_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

#evaluation function
def evaluate(board):
    score = 0

    for square,piece in board.piece_map().items():
        value = PIECES_VALUES[piece.piece_type]

        if piece.color == chess.WHITE:
            score += value
        else:
            score -= value
    return score
