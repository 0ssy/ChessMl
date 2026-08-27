import chess.pgn
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "games.pgn"
OUTPUT_FILE = BASE_DIR / "data" / "positions.csv"

MAX_POSITIONS = 500_000


def result_to_label(result):
    if result == "1-0":
        return 1.0

    if result == "0-1":
        return 0.0

    if result == "1/2-1/2":
        return 0.5

    return None


def extract_positions(input_file=INPUT_FILE, output_file=OUTPUT_FILE, max_positions=MAX_POSITIONS):
    positions = 0
    games = 0

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(input_file, "r", encoding="utf-8") as pgn_file:
        with open(
            output_file,
            "w",
            newline="",
            encoding="utf-8"
        ) as csv_file:

            writer = csv.writer(csv_file)
            writer.writerow(["fen", "result", "game_id", "ply"])

            while positions < max_positions:
                game = chess.pgn.read_game(pgn_file)

                if game is None:
                    break
                games += 1

                result = result_to_label(game.headers.get("Result"))

                if result is None:
                    continue

                board = game.board()
                ply = 0

                for move in game.mainline_moves():
                    if positions >= max_positions:
                        break

                    writer.writerow([
                        board.fen(),
                        result,
                        games,
                        ply,
                    ])

                    positions += 1
                    ply += 1
                    board.push(move)

    print(f"Extracted {positions} positions from {games} games.")


if __name__ == "__main__":
    extract_positions()