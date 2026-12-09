# embed_index.py
# Kaam: chunks.json ke har chunk ka embedding banana, FAISS index mein daalna,
# aur index ko disk par save / load karna.

import os
# Windows par kabhi "OMP: Error #15" aata hai, ye line usse bachati hai
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from app.config import DATA_DIR, INDEX_DIR, EMBEDDING_MODEL

CHUNKS_FILE = DATA_DIR / "chunks.json"           # Step 4 ka output
INDEX_FILE = INDEX_DIR / "faiss.index"           # FAISS index yahan save hoga
META_FILE = INDEX_DIR / "chunks_meta.json"       # chunks ki list (index ke saath)


def load_model():
    """Embedding model load karta hai (pehli baar internet se download hota hai)."""
    return SentenceTransformer(EMBEDDING_MODEL)


def build_index():
    """Saare chunks ke embeddings banata hai aur FAISS index save karta hai."""
    # 1) Chunks padho
    chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    print(f"Chunks mile: {len(chunks)}")

    # 2) Embedding ke liye text: page ka title + chunk ka text
    #    Title jodne se model ko pata rehta hai ki chunk kis test ke baare mein hai.
    texts = [f"{chunk['title']}. {chunk['text']}" for chunk in chunks]

    # 3) Text -> numbers
    model = load_model()
    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,   # vectors ko 1 length ka bana deta hai (cosine similarity ke liye)
    )
    embeddings = np.asarray(embeddings, dtype="float32")   # FAISS ko float32 chahiye

    # 4) FAISS index banao aur vectors daalo
    dimension = embeddings.shape[1]            # all-MiniLM-L6-v2 ke liye 384
    index = faiss.IndexFlatIP(dimension)       # IP = inner product (normalize karne par = cosine)
    index.add(embeddings)

    # 5) Disk par save karo
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_FILE))
    META_FILE.write_text(
        json.dumps(chunks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Embedding size   : {dimension}")
    print(f"Vectors in index : {index.ntotal}")
    print(f"Index saved      : {INDEX_FILE}")
    print(f"Metadata saved   : {META_FILE}")


def load_index():
    """Saved index aur chunks ki list wapas load karta hai."""
    if not INDEX_FILE.exists():
        raise FileNotFoundError(
            "FAISS index nahi mila. Pehle 'python -m app.embed_index' chalao."
        )
    index = faiss.read_index(str(INDEX_FILE))
    chunks = json.loads(META_FILE.read_text(encoding="utf-8"))
    return index, chunks


if __name__ == "__main__":
    build_index()