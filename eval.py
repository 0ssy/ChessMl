import chess

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

# Backward-compatible alias.
PIECES_VALUES = PIECE_VALUES

PHASE_WEIGHTS = {
    chess.PAWN: 0,
    chess.KNIGHT: 1,
    chess.BISHOP: 1,
    chess.ROOK: 2,
    chess.QUEEN: 4,
    chess.KING: 0,
}
MAX_PHASE = 24  # both sides at initial position


def _table_from_top_rows(rows):
    values = []
    for rank in range(8):
        row = rows[7 - rank]
        for file_index in range(8):
            values.append(row[file_index])
    return values


MG_PST = {
    chess.PAWN: _table_from_top_rows(
        [
            [0, 0, 0, 0, 0, 0, 0, 0],
            [5, 10, 10, -20, -20, 10, 10, 5],
            [5, -5, -10, 0, 0, -10, -5, 5],
            [0, 0, 0, 20, 20, 0, 0, 0],
            [5, 5, 10, 25, 25, 10, 5, 5],
            [10, 10, 20, 30, 30, 20, 10, 10],
            [50, 50, 50, 50, 50, 50, 50, 50],
            [0, 0, 0, 0, 0, 0, 0, 0],
        ]
    ),
    chess.KNIGHT: _table_from_top_rows(
        [
            [-50, -40, -30, -30, -30, -30, -40, -50],
            [-40, -20, 0, 0, 0, 0, -20, -40],
            [-30, 0, 10, 15, 15, 10, 0, -30],
            [-30, 5, 15, 20, 20, 15, 5, -30],
            [-30, 0, 15, 20, 20, 15, 0, -30],
            [-30, 5, 10, 15, 15, 10, 5, -30],
            [-40, -20, 0, 5, 5, 0, -20, -40],
            [-50, -40, -30, -30, -30, -30, -40, -50],
        ]
    ),
    chess.BISHOP: _table_from_top_rows(
        [
            [-20, -10, -10, -10, -10, -10, -10, -20],
            [-10, 0, 0, 0, 0, 0, 0, -10],
            [-10, 0, 5, 10, 10, 5, 0, -10],
            [-10, 5, 5, 10, 10, 5, 5, -10],
            [-10, 0, 10, 10, 10, 10, 0, -10],
            [-10, 10, 10, 10, 10, 10, 10, -10],
            [-10, 5, 0, 0, 0, 0, 5, -10],
            [-20, -10, -10, -10, -10, -10, -10, -20],
        ]
    ),
    chess.ROOK: _table_from_top_rows(
        [
            [0, 0, 0, 0, 0, 0, 0, 0],
            [5, 10, 10, 10, 10, 10, 10, 5],
            [-5, 0, 0, 0, 0, 0, 0, -5],
            [-5, 0, 0, 0, 0, 0, 0, -5],
            [-5, 0, 0, 0, 0, 0, 0, -5],
            [-5, 0, 0, 0, 0, 0, 0, -5],
            [-5, 0, 0, 0, 0, 0, 0, -5],
            [0, 0, 0, 5, 5, 0, 0, 0],
        ]
    ),
    chess.QUEEN: _table_from_top_rows(
        [
            [-20, -10, -10, -5, -5, -10, -10, -20],
            [-10, 0, 0, 0, 0, 0, 0, -10],
            [-10, 0, 5, 5, 5, 5, 0, -10],
            [-5, 0, 5, 5, 5, 5, 0, -5],
            [0, 0, 5, 5, 5, 5, 0, -5],
            [-10, 5, 5, 5, 5, 5, 0, -10],
            [-10, 0, 5, 0, 0, 0, 0, -10],
            [-20, -10, -10, -5, -5, -10, -10, -20],
        ]
    ),
    chess.KING: _table_from_top_rows(
        [
            [-30, -40, -40, -50, -50, -40, -40, -30],
            [-30, -40, -40, -50, -50, -40, -40, -30],
            [-30, -40, -40, -50, -50, -40, -40, -30],
            [-30, -40, -40, -50, -50, -40, -40, -30],
            [-20, -30, -30, -40, -40, -30, -30, -20],
            [-10, -20, -20, -20, -20, -20, -20, -10],
            [20, 20, 0, 0, 0, 0, 20, 20],
            [20, 30, 10, 0, 0, 10, 30, 20],
        ]
    ),
}

EG_PST = {
    chess.PAWN: [int(v * 0.5) for v in MG_PST[chess.PAWN]],
    chess.KNIGHT: [int(v * 0.5) for v in MG_PST[chess.KNIGHT]],
    chess.BISHOP: [int(v * 0.5) for v in MG_PST[chess.BISHOP]],
    chess.ROOK: [int(v * 0.5) for v in MG_PST[chess.ROOK]],
    chess.QUEEN: [int(v * 0.5) for v in MG_PST[chess.QUEEN]],
    chess.KING: _table_from_top_rows(
        [
            [-50, -40, -30, -20, -20, -30, -40, -50],
            [-30, -20, -10, 0, 0, -10, -20, -30],
            [-30, -10, 20, 30, 30, 20, -10, -30],
            [-30, -10, 30, 40, 40, 30, -10, -30],
            [-30, -10, 30, 40, 40, 30, -10, -30],
            [-30, -10, 20, 30, 30, 20, -10, -30],
            [-30, -30, 0, 0, 0, 0, -30, -30],
            [-50, -30, -30, -30, -30, -30, -30, -50],
        ]
    ),
}


def game_phase(board):
    phase = 0
    for piece in board.piece_map().values():
        phase += PHASE_WEIGHTS[piece.piece_type]
    return min(1.0, max(0.0, phase / MAX_PHASE))


def evaluate(board):
    material_score = 0
    mg_score = 0
    eg_score = 0

    for square, piece in board.piece_map().items():
        piece_type = piece.piece_type
        material_value = PIECE_VALUES[piece_type]

        perspective_square = (
            square if piece.color == chess.WHITE else chess.square_mirror(square)
        )
        mg_value = MG_PST[piece_type][perspective_square]
        eg_value = EG_PST[piece_type][perspective_square]

        if piece.color == chess.WHITE:
            material_score += material_value
            mg_score += mg_value
            eg_score += eg_value
        else:
            material_score -= material_value
            mg_score -= mg_value
            eg_score -= eg_value

    phase = game_phase(board)
    blended_pst = phase * mg_score + (1.0 - phase) * eg_score
    return int(material_score + blended_pst)
