# chunker.py
# Kaam: data/raw/ ki har .txt file ko 300-500 word ke chunks mein todna,
# aur har chunk ke saath uska source URL jodna.
# Output: data/chunks.json

import json

from app.config import RAW_DIR, DATA_DIR

# --- Chunk size ki settings ---
TARGET_WORDS = 400     # itne words ke baad hum naya chunk shuru karte hain
MAX_WORDS = 500        # kisi bhi chunk mein isse zyada words nahi
MIN_LAST_WORDS = 150   # aakhri chunk isse chhota ho to pichle se jod denge

CHUNKS_FILE = DATA_DIR / "chunks.json"


def count_words(text):
    """Text mein kitne words hain."""
    return len(text.split())


def read_document(path):
    """
    Ek .txt file padhta hai aur do cheezein return karta hai:
    1) meta  -> {"SOURCE_URL": ..., "TITLE": ..., "TERM": ...}
    2) body  -> asli content ka text
    """
    raw = path.read_text(encoding="utf-8")

    # Step 2 mein humne header aur body ke beech "---" line rakhi thi
    header, _, body = raw.partition("\n---\n")

    meta = {}
    for line in header.splitlines():
        if ": " in line:
            key, value = line.split(": ", 1)
            meta[key.strip()] = value.strip()

    return meta, body.strip()


def split_into_chunks(body):
    """
    Body ko chunks mein todta hai.
    Hum line-by-line (paragraph-by-paragraph) jodte jaate hain,
    taaki beech vaakya (sentence) na kate.
    """
    lines = [line for line in body.splitlines() if line.strip()]

    chunks = []
    current = []        # abhi ke chunk ki lines
    current_count = 0   # abhi ke chunk ke words

    for line in lines:
        words = line.split()

        # Bahut lambi single line (500 words se zyada): seedha words se kaato
        if len(words) > MAX_WORDS:
            if current:
                chunks.append("\n".join(current))
                current, current_count = [], 0
            for i in range(0, len(words), TARGET_WORDS):
                chunks.append(" ".join(words[i:i + TARGET_WORDS]))
            continue

        # Naya chunk shuru karo agar:
        #  - abhi ka chunk target size tak pahunch gaya, YA
        #  - ye line jodne se 500 words paar ho jaayenge
        if current and (current_count >= TARGET_WORDS
                        or current_count + len(words) > MAX_WORDS):
            chunks.append("\n".join(current))
            current, current_count = [], 0

        current.append(line)
        current_count += len(words)

    # Bacha hua hissa bhi save karo
    if current:
        chunks.append("\n".join(current))

    # Agar aakhri chunk bahut chhota hai aur pichle ke saath fit ho jaata hai, to jod do
    if (len(chunks) > 1
            and count_words(chunks[-1]) < MIN_LAST_WORDS
            and count_words(chunks[-2]) + count_words(chunks[-1]) <= MAX_WORDS):
        last = chunks.pop()
        chunks[-1] = chunks[-1] + "\n" + last

    return chunks


def main():
    all_chunks = []

    for path in sorted(RAW_DIR.glob("*.txt")):
        meta, body = read_document(path)
        term = meta.get("TERM", path.stem)
        title = meta.get("TITLE", term)
        url = meta.get("SOURCE_URL", "")

        pieces = split_into_chunks(body)

        for number, text in enumerate(pieces, start=1):
            all_chunks.append({
                "chunk_id": f"{term}_{number}",   # jaise hemoglobin_1
                "term": term,
                "title": title,
                "source_url": url,                # citation ke liye
                "text": text,
                "word_count": count_words(text),
            })

        print(f"{path.name:30} -> {len(pieces)} chunk(s)")

    # Sab chunks ko ek JSON file mein save karo
    CHUNKS_FILE.write_text(
        json.dumps(all_chunks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Chhota sa summary
    sizes = [chunk["word_count"] for chunk in all_chunks]
    print("\n---------------------------------")
    print(f"Total documents : {len(list(RAW_DIR.glob('*.txt')))}")
    print(f"Total chunks    : {len(all_chunks)}")
    print(f"Chunk size      : min {min(sizes)}, max {max(sizes)}, "
          f"average {sum(sizes) // len(sizes)} words")
    print(f"Saved in        : {CHUNKS_FILE}")


if __name__ == "__main__":
    main()