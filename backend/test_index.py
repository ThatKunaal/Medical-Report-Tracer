# test_index.py
# Saved index load karke kuch sawaal search karta hai.

from app.embed_index import load_index, load_model

index, chunks = load_index()
model = load_model()

print(f"Index load hua. Vectors: {index.ntotal}, Chunks: {len(chunks)}\n")

queries = [
    "What is hemoglobin?",
    "creatinine kidney test",
    "TSH thyroid stimulating hormone",
]

for query in queries:
    # Sawaal ko bhi wahi model se embedding mein badlo
    query_vector = model.encode([query], normalize_embeddings=True).astype("float32")

    # Top 3 sabse paas wale chunks dhundo
    scores, ids = index.search(query_vector, 3)

    print(f"Query: {query}")
    for score, chunk_id in zip(scores[0], ids[0]):
        chunk = chunks[chunk_id]
        print(f"   {score:.3f}  {chunk['chunk_id']:20} {chunk['source_url']}")
    print()