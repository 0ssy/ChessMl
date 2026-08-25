from board import Board
from eval import evaluate


board = Board()

print("Starting:", evaluate(board))

move = board.legal_moves()[0]
board.push(move)

print("After move:", evaluate(board))

board.pop()

print("After undo:", evaluate(board))