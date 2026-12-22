import os
from pathlib import Path

from ask import compare, load_index

cases = [
    ("Каким ходом белых закончилась партия №6 1997 года между Deep Blue и Каспаровым?",
     "F67", "Deep Blue завершил партию ходом 19.c4. Результат 1-0."),
    ("Какой последний ход сделал компьютер в заключительной игре реванша с Гарри Каспаровым в 1997 году?",
     "F67", "Последняя запись в шестой партии — 19.c4, ход белых."),
    ("В партии №4 1997 года после 1.e4 c6 2.d4 что сыграл Каспаров чёрными?",
     "F52", "2...d6. В партии №6 (F65) при том же начале было 2...d5."),
    ("Сколько шахматных позиций в секунду мог оценивать Deep Blue в 1997 году?",
     None, "В записях партий нет характеристик компьютера. По данным [IBM](https://www.ibm.com/history/deep-blue) — 200 млн позиций в секунду."),
]


def experiment():
    index = load_index()
    report = [
        "# Каспаров и Deep Blue. Матчи 1996 и 1997 годов",
        "Источник — [PGN Mentor, Garry Kasparov](https://www.pgnmentor.com/players/Kasparov.zip). "
        "В поле source после названия указаны год, партия и ходы. Выборка из архива — games.pgn. "
        "Нотация сохранена в SAN. Оценки добавлены отдельно при обработке в Stockfish 17.1 "
        "(глубина 12, один поток, 32 МиБ хеша). Положительная оценка в пользу белых. "
        "Она отражает анализ Stockfish, а не вычисления Deep Blue во время партии.",
        f"Фрагментов — {len(index[0])}. Модель эмбеддингов — {os.environ['EMBEDDING_MODEL']}. "
        f"Генератор — {os.environ['LLM_MODEL']}.",
    ]
    for number, (question, target, expected) in enumerate(cases, 1):
        hits, rag, plain = compare(index, question)
        report.extend([f"## {number}. {question}", f"Ожидание ({target or 'вне корпуса'}) — {expected}"])
        ids = []
        for row, score in hits:
            ids.append(row["id"])
            lines = row["text"].splitlines()
            excerpt = lines[-1] if number <= 2 else " ".join(lines[1:3])
            report.append(f"**{row['id']} · {score:.3f}** {row['source']} — {excerpt}")
        report.extend(["### С RAG", rag, "### Без RAG", plain, "### Разбор"])
        if target:
            location = f"на месте {ids.index(target)+1}" if target in ids else "вне тройки"
            report.append(f"{target} {location}.")
        else:
            report.append("Ни один фрагмент не содержит скорости перебора позиций.")
        Path("experiment.md").write_text("\n\n".join(report), encoding="utf-8")


if __name__ == "__main__":
    experiment()
