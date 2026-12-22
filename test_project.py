import re
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import chess.pgn
import numpy as np

from ask import search
from build_index import corpus, embed, matrix


class Checks(unittest.TestCase):
    def test_games(self):
        rows = corpus()
        self.assertEqual(len(rows), 67)
        with open("games.pgn", encoding="utf-8") as file:
            for _ in range(12):
                game = chess.pgn.read_game(file)
                key = f"{game.headers['Date'][:4]}, партия №{game.headers['Round']}."
                texts = [r["text"] for r in rows if r["text"].startswith(key)]
                lines = [line for text in texts for line in text.splitlines()[1:]]
                pairs = re.findall(r"(\S+) \(([+#-]?[-+]?\d+)\)", " ".join(lines))
                board = game.board()
                for (token, score), move in zip(pairs, game.mainline_moves(), strict=True):
                    self.assertEqual(board.san(move), token)
                    board.push(move)
            self.assertIsNone(chess.pgn.read_game(file))

    @patch.dict("os.environ", EMBEDDING_MODEL="test")
    def test_order(self):
        api = Mock()
        api.embeddings.create.return_value.data = [
            SimpleNamespace(index=1, embedding=[2]), SimpleNamespace(index=0, embedding=[1])
        ]
        self.assertEqual(embed(api, ["F07", "F12"], "DOCUMENT_PREFIX"), [[1], [2]])

    def test_invalid(self):
        for values in ([[0, 0]], [[1], [1, 2]], [[float("nan")]], [[]]):
            with self.assertRaises(ValueError):
                matrix(values)

    @patch("ask.client")
    @patch("ask.embed", return_value=[[2, 0]])
    def test_cosine(self, embed_mock, client_mock):
        docs = matrix([[1, 0.01], [1, 0], [0, 3], [-1, 0]])
        docs /= np.linalg.norm(docs, axis=1, keepdims=True)
        hits = search((list("ABCD"), docs), "тест")
        self.assertEqual([row for row, _ in hits], list("BAC"))
        self.assertAlmostEqual(hits[1][1], 1 / np.sqrt(1.0001))


if __name__ == "__main__":
    unittest.main()
