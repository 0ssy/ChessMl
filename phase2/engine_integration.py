import search
from board import Board
from inference import NeuralEvaluator


def find_best_move_with_nn(board, depth, model_path=None):
    evaluator = NeuralEvaluator(model_path=model_path) if model_path is not None else NeuralEvaluator()
    search.set_evaluator(evaluator.evaluate_white_perspective)
    try:
        return search.find_best_move(board, depth)
    finally:
        search.reset_evaluator()


if __name__ == "__main__":
    board = Board()
    best_move, best_score = find_best_move_with_nn(board, depth=3)
    print("Best move (NN eval):", best_move)
    print("Best score (NN eval):", best_score)
