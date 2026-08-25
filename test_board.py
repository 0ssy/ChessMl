from board import Board


board = Board()

print("Turn:", "White" if board.turn else "Black")
print("Legal moves:", len(board.legal_moves()))
print("FEN:", board.fen())

move = board.legal_moves()[0]

print("Playing:", move)

board.push(move)

print("Turn after move:", "White" if board.turn else "Black")
print("FEN:", board.fen())

board.pop()

print("After undo:")
print("Turn:", "White" if board.turn else "Black")
print("FEN:", board.fen())