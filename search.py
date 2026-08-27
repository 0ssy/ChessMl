import chess
from dataclasses import dataclass
from time import monotonic

import eval as classical_eval
from eval import PIECE_VALUES

MATE_SCORE = 1_000_000
EXACT = 0
LOWERBOUND = 1
UPPERBOUND = 2


@dataclass
class TTEntry:
    depth: int
    score: int
    flag: int
    best_move: chess.Move | None


class SearchTimeout(Exception):
    pass


# global counters and state
nodes = 0
transposition_table = {}
_time_limit = None
_search_start = None
evaluation_fn = classical_eval.evaluate


def reset_search_state(clear_tt=False):
    global nodes
    nodes = 0
    if clear_tt:
        transposition_table.clear()


def set_evaluator(func):
    global evaluation_fn
    evaluation_fn = func


def reset_evaluator():
    global evaluation_fn
    evaluation_fn = classical_eval.evaluate


def move_order_score(board, move):
    if not board.is_capture(move):
        return 0

    attacker = board.piece_at(move.from_square)

    if board.is_en_passant(move):
        victim_value = PIECE_VALUES[chess.PAWN]
    else:
        victim = board.piece_at(move.to_square)
        if victim is None:
            return 0
        victim_value = PIECE_VALUES[victim.piece_type]

    if attacker is None:
        return 0

    attacker_value = PIECE_VALUES[attacker.piece_type]
    return 10 * victim_value - attacker_value


def _configure_search_timer(time_limit_seconds):
    global _time_limit
    global _search_start
    _time_limit = time_limit_seconds
    _search_start = monotonic()


def _clear_search_timer():
    global _time_limit
    global _search_start
    _time_limit = None
    _search_start = None


def _check_time_limit():
    if _time_limit is None or _search_start is None:
        return
    if monotonic() - _search_start >= _time_limit:
        raise SearchTimeout("Search exceeded the configured time limit.")


def _terminal_score(board):
    if board.is_checkmate():
        return -MATE_SCORE
    return 0


def _ordered_moves(board, preferred_move=None, captures_only=False):
    moves = list(board.legal_moves())

    if captures_only:
        moves = [move for move in moves if board.is_capture(move)]

    moves.sort(key=lambda move: move_order_score(board, move), reverse=True)

    if preferred_move is not None:
        for index, move in enumerate(moves):
            if move == preferred_move:
                moves.insert(0, moves.pop(index))
                break

    return moves


def quiescence(board, alpha, beta):
    global nodes
    nodes += 1
    _check_time_limit()

    if board.is_game_over():
        return _terminal_score(board)

    stand_pat = evaluation_fn(board) * (1 if board.turn == chess.WHITE else -1)
    if stand_pat >= beta:
        return stand_pat
    if stand_pat > alpha:
        alpha = stand_pat

    for move in _ordered_moves(board, captures_only=True):
        board.push(move)
        score = -quiescence(board, -beta, -alpha)
        board.pop()

        if score >= beta:
            return score
        if score > alpha:
            alpha = score

    return alpha


def negamax(board, depth, alpha, beta):
    global nodes
    nodes += 1
    _check_time_limit()

    if board.is_game_over():
        return _terminal_score(board)
    if depth == 0:
        return quiescence(board, alpha, beta)

    key = board.zobrist_hash()
    alpha_original = alpha
    tt_entry = transposition_table.get(key)
    preferred_move = None

    if tt_entry is not None:
        preferred_move = tt_entry.best_move
        if tt_entry.depth >= depth:
            if tt_entry.flag == EXACT:
                return tt_entry.score
            if tt_entry.flag == LOWERBOUND:
                alpha = max(alpha, tt_entry.score)
            elif tt_entry.flag == UPPERBOUND:
                beta = min(beta, tt_entry.score)
            if alpha >= beta:
                return tt_entry.score

    best = -float("inf")
    best_move = None

    for move in _ordered_moves(board, preferred_move=preferred_move):
        board.push(move)
        score = -negamax(board, depth - 1, -beta, -alpha)
        board.pop()

        if score > best:
            best = score
            best_move = move

        alpha = max(alpha, best)
        if alpha >= beta:
            break

    if best <= alpha_original:
        flag = UPPERBOUND
    elif best >= beta:
        flag = LOWERBOUND
    else:
        flag = EXACT

    transposition_table[key] = TTEntry(depth=depth, score=best, flag=flag, best_move=best_move)
    return best


def find_best_move(board, depth):
    best_score = -float("inf")
    best_move = None

    alpha = -float("inf")
    beta = float("inf")

    preferred_move = None
    root_entry = transposition_table.get(board.zobrist_hash())
    if root_entry is not None:
        preferred_move = root_entry.best_move

    for move in _ordered_moves(board, preferred_move=preferred_move):
        board.push(move)
        score = -negamax(board, depth - 1, -beta, -alpha)

        board.pop()
        if score > best_score:
            best_score = score
            best_move = move
        alpha = max(alpha, best_score)
        if alpha >= beta:
            break
    return best_move, best_score


def iterative_deepening(board, max_depth, time_limit_seconds=None):
    reset_search_state(clear_tt=False)

    best_move = None
    best_score = -float("inf")
    completed_depth = 0

    _configure_search_timer(time_limit_seconds)
    try:
        for depth in range(1, max_depth + 1):
            move, score = find_best_move(board, depth)
            if move is not None:
                best_move = move
                best_score = score
            completed_depth = depth
    except SearchTimeout:
        pass
    finally:
        _clear_search_timer()

    return best_move, best_score, completed_depth
