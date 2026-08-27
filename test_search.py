import search

from board import Board
from search import find_best_move, iterative_deepening


board = Board()

search.reset_search_state(clear_tt=True)

best_move, best_score = find_best_move(board, 4)

print("Best move:", best_move)
print("Best score:", best_score)
print("Nodes searched:", search.nodes)

search.reset_search_state(clear_tt=True)

id_move, id_score, id_depth = iterative_deepening(
    board,
    max_depth=4,
    time_limit_seconds=2.0,
)

print("Iterative best move:", id_move)
print("Iterative best score:", id_score)
print("Completed depth:", id_depth)
print("Iterative nodes searched:", search.nodes)