import json
import os
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import DefaultHttpxClient, OpenAI
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

load_dotenv(os.getenv("RAG_CONFIG", ".env"))


class Fragment(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    id: str = Field(pattern=r"^F[0-9]+$")
    text: str = Field(min_length=1)
    source: str = Field(min_length=1)


def client(url):
    return OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ[url],
                  http_client=DefaultHttpxClient(trust_env=False), timeout=600, max_retries=1)


def corpus():
    rows = TypeAdapter(list[Fragment]).validate_json(Path("corpus.json").read_bytes())
    if len(rows) < 3 or len({r.id for r in rows}) != len(rows):
        raise ValueError("Нужно минимум три записи с разными id")
    return [r.model_dump() for r in rows]


def matrix(vectors):
    values = np.asarray(vectors, dtype=float)
    if values.ndim != 2 or not values.shape[1] or not np.isfinite(values).all():
        raise ValueError("Проверьте размерность и значения векторов")
    if (np.linalg.norm(values, axis=1) == 0).any():
        raise ValueError("У нулевого вектора нет направления")
    return values


def embed(api, texts, prefix):
    inputs = [os.getenv(prefix, "") + text for text in texts]
    response = api.embeddings.create(model=os.environ["EMBEDDING_MODEL"], input=inputs,
                                     encoding_format="float")
    ordered = sorted(response.data, key=lambda item: item.index)
    if [item.index for item in ordered] != list(range(len(inputs))):
        raise ValueError("API вернул неверные индексы")
    return [item.embedding for item in ordered]


def settings():
    return {key: os.getenv(key, "") for key in ("EMBEDDING_MODEL", "DOCUMENT_PREFIX", "QUERY_PREFIX")}


def build():
    rows = corpus()
    api = client("EMBEDDING_BASE_URL")
    probe = embed(api, ["Первый ход белых"], "QUERY_PREFIX")
    print("Размерность:", matrix(probe).shape[1])
    for start in range(0, len(rows), 4):
        batch = rows[start:start + 4]
        vectors = embed(api, [r["text"] for r in batch], "DOCUMENT_PREFIX")
        for row, vector in zip(batch, vectors, strict=True):
            row["embedding"] = vector
        print("Обработано:", start + len(batch), "из", len(rows))
    matrix(probe + [r["embedding"] for r in rows])
    Path("index.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    Path("settings.json").write_text(json.dumps(settings(), indent=2), encoding="utf-8")
    print("Записей:", len(rows))


if __name__ == "__main__":
    build()


