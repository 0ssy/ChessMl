import chess
import chess.polyglot


class Board:
    def __init__(self):
        self._board = chess.Board()  # code interacts with board, not with python-chess

    def legal_moves(self):
        return list(self._board.legal_moves)

    def push(self, move):
        self._board.push(move)

    def pop(self):
        return self._board.pop()

    def is_game_over(self):
        return self._board.is_game_over()

    def is_checkmate(self):
        return self._board.is_checkmate()

    def is_stalemate(self):
        return self._board.is_stalemate()

    def result(self):
        return self._board.result()

    @property
    def turn(self):
        return self._board.turn

    def piece_map(self):
        return self._board.piece_map()

    def piece_at(self, square):
        return self._board.piece_at(square)

    def is_capture(self, move):
        return self._board.is_capture(move)

    def is_en_passant(self, move):
        return self._board.is_en_passant(move)

    def zobrist_hash(self):
        return chess.polyglot.zobrist_hash(self._board)

    def fen(self):
        return self._board.fen()