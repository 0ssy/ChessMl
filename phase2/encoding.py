import chess
import torch

CHANNELS = {
    (chess.WHITE, chess.PAWN): 0,
    (chess.WHITE, chess.KNIGHT): 1,
    (chess.WHITE, chess.BISHOP): 2,
    (chess.WHITE, chess.ROOK): 3,
    (chess.WHITE, chess.QUEEN): 4,
    (chess.WHITE, chess.KING): 5,
    (chess.BLACK, chess.PAWN): 6,
    (chess.BLACK, chess.KNIGHT): 7,
    (chess.BLACK, chess.BISHOP): 8,
    (chess.BLACK, chess.ROOK): 9,
    (chess.BLACK, chess.QUEEN): 10,
    (chess.BLACK, chess.KING): 11,
}


def encode_board(board):
    tensor = torch.zeros((12, 8, 8), dtype=torch.float32)

    for square, piece in board.piece_map().items():
        channel = CHANNELS[(piece.color, piece.piece_type)]
        rank = chess.square_rank(square)
        file_index = chess.square_file(square)
        tensor[channel, rank, file_index] = 1.0

    return tensor


if __name__ == "__main__":
    board = chess.Board()
    encoded = encode_board(board)
    print(encoded.shape)
    print("White king @ e1:", encoded[5, 0, 4].item())