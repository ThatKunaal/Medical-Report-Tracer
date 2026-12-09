# retriever.py
# Kaam: ek lab term lena aur knowledge base se top 3 relevant chunks
# (source URL ke saath) wapas dena.

import os
# Windows par kabhi "OMP: Error #15" aata hai, ye line usse bachati hai
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from app.embed_index import load_index, load_model

TOP_K = 3          # kitne chunks wapas dene hain
MIN_SCORE = 0.25   # isse kam score wale chunks ko "irrelevant" maan ke hata do

# Model aur index ek hi baar load honge (baar-baar load karna slow hota hai)
_model = None
_index = None
_chunks = None


def _load_once():
    """Pehli baar bulane par model + index load karta hai, uske baad wahi use hota hai."""
    global _model, _index, _chunks
    if _model is None:
        _index, _chunks = load_index()
        _model = load_model()


def retrieve(term, top_k=TOP_K):
    """
    term  : lab test ka naam, jaise "Hemoglobin" ya "ALT (SGPT)"
    return: chunks ki list (sabse relevant pehle). Kuch na mile to khaali list [].
    """
    term = term.strip()
    if not term:
        return []

    _load_once()

    # Sirf "Hemoglobin" search karne ki jagah poora sawaal banate hain,
    # isse knowledge base ke chunks se behtar match hota hai.
    query = f"{term} blood test: what it measures and what the results mean"

    # Sawaal -> embedding -> FAISS mein top_k paas wale chunks
    query_vector = _model.encode([query], normalize_embeddings=True).astype("float32")
    scores, ids = _index.search(query_vector, top_k)

    results = []
    for score, chunk_id in zip(scores[0], ids[0]):
        if chunk_id == -1:            # FAISS ko kuch nahi mila
            continue
        if score < MIN_SCORE:         # bahut kam match, chhod do
            continue

        chunk = _chunks[chunk_id]
        results.append({
            "chunk_id": chunk["chunk_id"],
            "term": chunk["term"],
            "title": chunk["title"],
            "source_url": chunk["source_url"],   # citation ke liye
            "text": chunk["text"],
            "score": round(float(score), 3),
        })

    return results