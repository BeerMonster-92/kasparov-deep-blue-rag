import json
import os
from pathlib import Path

import numpy as np

from build_index import build, client, corpus, embed, matrix, settings

RULES = (
    "Отвечай кратко по-русски. Если есть фрагменты, используй только их, проверь год, "
    "номер партии и цвет. Подтверди ответ ходом или цитатой и ссылкой [Fxx]. "
    "Если данных мало, укажи, чего не хватает. Без фрагментов отвечай по своим знаниям."
)


def load_index():
    if not Path("index.json").exists():
        build()
    rows = json.loads(Path("index.json").read_bytes())
    vectors = matrix([r.pop("embedding") for r in rows])
    if rows != corpus() or json.loads(Path("settings.json").read_bytes()) != settings():
        raise ValueError("Индекс устарел. Выполните python build_index.py")
    return rows, vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def search(index, question):
    rows, documents = index
    q = matrix(embed(client("EMBEDDING_BASE_URL"), [question], "QUERY_PREFIX"))[0]
    scores = documents @ (q / np.linalg.norm(q))
    best = np.argsort(-scores, kind="stable")[:3]
    return [(rows[i], float(scores[i])) for i in best]


def answer(api, prompt):
    response = api.responses.create(model=os.environ["LLM_MODEL"], instructions=RULES,
                                    input=prompt, max_output_tokens=800, store=False)
    if response.status == "incomplete" or not response.output_text.strip():
        raise ValueError("Неполный ответ модели. Проверьте лимит генерации")
    return response.output_text.strip()


def compare(index, question):
    hits = search(index, question)
    for row, score in hits:
        print(row["id"], f"{score:.3f}", row["source"])
    context = "\n\n".join(f"[{r['id']}] {r['text']}" for r, _ in hits)
    prompt = f"Фрагменты:\n{context}\n\nВопрос: {question}"
    print(RULES, prompt, sep="\n")
    api = client("LLM_BASE_URL")
    rag = answer(api, prompt)
    print("С RAG:", rag)
    plain = answer(api, question)
    print("Без RAG:", plain)
    return hits, rag, plain


if __name__ == "__main__":
    index = load_index()
    while question := input("Вопрос (Enter для выхода): ").strip():
        compare(index, question)
