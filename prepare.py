import json
import sys
from pathlib import Path

import chess.engine
import chess.pgn


def analyse(game, engine):
    board = game.board()
    moves = []
    for move in game.mainline_moves():
        if board.turn == chess.WHITE:
            moves.append(f"{board.fullmove_number}.")
        notation = board.san(move)
        board.push(move)
        score = engine.analyse(board, chess.engine.Limit(depth=12))["score"].white()
        moves[-1] += f" {notation} ({score})"
    return moves


def player(name):
    return "Deep Blue" if "Blue" in name else "Каспаров"


def fragments(game, moves):
    h = game.headers
    title = f"{h['Date'][:4]}, партия №{h['Round']}"
    count = (len(moves) + 8) // 9
    for i in range(count):
        start = i * len(moves) // count
        end = (i + 1) * len(moves) // count
        span = f"ходы {start + 1}–{end}"
        stage = "Начало" if not start else "Концовка" if end == len(moves) else "Продолжение"
        text = (
            f"{title}. Белые — {player(h['White'])}, чёрные — {player(h['Black'])}. "
            f"Результат {h['Result']}. {stage}, {span}. "
            "Stockfish 17.1 после каждого полухода (сантипешки за белых, # означает мат в указанное число ходов).\n"
            + "\n".join(moves[start:end])
        )
        yield {"text": text, "source": f"PGN Mentor, Garry Kasparov, {title}, {span}"}


def main():
    records = []
    with open("games.pgn", encoding="utf-8") as file, chess.engine.SimpleEngine.popen_uci(sys.argv[1]) as engine:
        if engine.id["name"] != "Stockfish 17.1":
            raise ValueError(engine.id)
        engine.configure({"Threads": 1, "Hash": 32})
        while game := chess.pgn.read_game(file):
            if game.errors:
                raise ValueError(game.errors)
            engine.configure({"Clear Hash": None})
            for part in fragments(game, analyse(game, engine)):
                records.append({"id": f"F{len(records)+1:02}", **part})
    Path("corpus.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
