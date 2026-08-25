import search

from board import Board
from search import find_best_move


board = Board()

search.nodes = 0

best_move, best_score = find_best_move(board, 4)

print("Best move:", best_move)
print("Best score:", best_score)
print("Nodes searched:", search.nodes)