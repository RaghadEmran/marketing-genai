import os
import uuid
from typing import List, Dict, Any
from app.config import DATA_DIR
from app.rag.ingest import ingest_file
from app.rag.chunking import chunk_text
from app.rag.embeddings import embed_texts
from app.rag.vector_store import save_index

def save_uploaded_file(campaign_id: str, uploaded_file) -> str:
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    upload_dir = os.path.join(DATA_DIR, "campaigns", campaign_id, "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    fname = f"{uuid.uuid4()}{ext}"
    path = os.path.join(upload_dir, fname)
    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return path

def build_campaign_knowledge(campaign_id: str, file_paths: List[str]) -> Dict[str, Any]:
    all_chunks: List[str] = []
    for p in file_paths:
        text, _ = ingest_file(p)
        all_chunks.extend([c for c in chunk_text(text) if c.strip()])

    if not all_chunks:
        return {"ok": False, "message": "No text extracted from files."}

    vecs = embed_texts(all_chunks)
    save_index(campaign_id, vecs, all_chunks)
    return {"ok": True, "chunks": len(all_chunks)}
