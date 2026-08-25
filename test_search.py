from board import Board
from search import negamax


board = Board()

print("Depth 1:", negamax(board, 1))
print("Depth 2:", negamax(board, 2))