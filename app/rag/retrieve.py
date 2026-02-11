from app.rag.embeddings import embed_texts
from app.rag.vector_store import has_index, search

def retrieve_context(campaign_id: str, query: str, top_k: int = 6) -> str:
    if not has_index(campaign_id):
        return "No knowledge files uploaded for this campaign yet."
    qv = embed_texts([query])
    chunks = search(campaign_id, qv, top_k=top_k)
    if not chunks:
        return "No relevant context found."
    return "\n\n---\n\n".join(chunks)
