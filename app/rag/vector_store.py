import os
import json
from typing import List, Tuple
import numpy as np
import faiss
from app.config import DATA_DIR

def _campaign_dir(campaign_id: str) -> str:
    path = os.path.join(DATA_DIR, "campaigns", campaign_id)
    os.makedirs(path, exist_ok=True)
    return path

def index_paths(campaign_id: str) -> Tuple[str, str]:
    d = _campaign_dir(campaign_id)
    return os.path.join(d, "faiss.index"), os.path.join(d, "meta.json")

def save_index(campaign_id: str, vectors: np.ndarray, chunks: List[str]) -> None:
    index_file, meta_file = index_paths(campaign_id)
    dim = vectors.shape[1]
    index = faiss.IndexFlatIP(dim)
    faiss.normalize_L2(vectors)
    index.add(vectors)
    faiss.write_index(index, index_file)
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump({"chunks": chunks}, f, ensure_ascii=False, indent=2)

def has_index(campaign_id: str) -> bool:
    index_file, meta_file = index_paths(campaign_id)
    return os.path.exists(index_file) and os.path.exists(meta_file)

def search(campaign_id: str, query_vec: np.ndarray, top_k: int = 6) -> List[str]:
    index_file, meta_file = index_paths(campaign_id)
    index = faiss.read_index(index_file)
    with open(meta_file, "r", encoding="utf-8") as f:
        meta = json.load(f)

    v = query_vec.astype("float32")
    faiss.normalize_L2(v)
    _, ids = index.search(v, top_k)

    out = []
    for idx in ids[0]:
        if idx == -1:
            continue
        out.append(meta["chunks"][idx])
    return out
