from typing import List
import numpy as np
from openai import OpenAI
from app.config import OPENAI_API_KEY

EMBED_MODEL = "text-embedding-3-small"

def _client() -> OpenAI:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is missing in .env")
    return OpenAI(api_key=OPENAI_API_KEY)

def embed_texts(texts: List[str]) -> np.ndarray:
    c = _client()
    res = c.embeddings.create(model=EMBED_MODEL, input=texts)
    vectors = [d.embedding for d in res.data]
    return np.array(vectors, dtype="float32")
