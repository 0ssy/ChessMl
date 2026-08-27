from pathlib import Path

import chess
import torch

from encoding import encode_board
from model import ChessValueNet

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MODEL_PATH = BASE_DIR / "chess_value_model.pt"


class NeuralEvaluator:
    def __init__(self, model_path=DEFAULT_MODEL_PATH, device="cpu"):
        self.device = device
        self.model = ChessValueNet().to(device)
        state = torch.load(model_path, map_location=device)
        self.model.load_state_dict(state)
        self.model.eval()

    def evaluate_white_perspective(self, board):
        tensor = encode_board(board).unsqueeze(0).to(self.device)
        with torch.no_grad():
            prediction = self.model(tensor).item()
        return (prediction - 0.5) * 2.0

    def evaluate_side_to_move(self, board):
        score = self.evaluate_white_perspective(board)
        if board.turn == chess.BLACK:
            return -score
        return score


def evaluate_fen(fen, model_path=DEFAULT_MODEL_PATH):
    board = chess.Board(fen)
    evaluator = NeuralEvaluator(model_path=model_path)
    score = evaluator.evaluate_side_to_move(board)
    return score


if __name__ == "__main__":
    board = chess.Board()
    evaluator = NeuralEvaluator()
    print("Initial position NN score:", evaluator.evaluate_side_to_move(board))