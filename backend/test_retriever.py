# test_retriever.py
# retrieve() function ko alag-alag terms par test karta hai.

from app.retriever import retrieve

terms = [
    "Hemoglobin",
    "HbA1c",
    "ALT (SGPT)",
    "Fasting Glucose",
    "HDL Cholesterol",
    "Urea",
    "Vitamin D",
    "Banana smoothie",     # jaan-boojh ke galat term, kuch relevant nahi milna chahiye
]

for term in terms:
    results = retrieve(term)
    print(f"\nTerm: {term}")

    if not results:
        print("   -> Kuch nahi mila (not found in sources)")
        continue

    for r in results:
        print(f"   {r['score']:.3f}  {r['chunk_id']:18} {r['source_url']}")