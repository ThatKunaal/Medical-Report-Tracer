# collect_kb.py
# Kaam: MedlinePlus / WHO ke pages download karke data/raw/ mein .txt files banana.
# Har file ke upar SOURCE_URL likha hota hai, taaki baad mein citation de sakein.

import re
import time
import requests
from bs4 import BeautifulSoup

from app.config import RAW_DIR

# ---------------------------------------------------------------
# Pages ki list: (term ka naam, page ka URL)
# Term ka naam hi file ka naam banega, jaise hemoglobin.txt
# ---------------------------------------------------------------
ML = "https://medlineplus.gov/lab-tests/"   # MedlinePlus lab tests ka common hissa

PAGES = [
    ("hemoglobin",     ML + "hemoglobin-test/"),
    ("cbc",            ML + "complete-blood-count-cbc/"),
    ("wbc",            ML + "white-blood-count-wbc/"),
    ("rbc",            ML + "red-blood-cell-rbc-count/"),
    ("platelets",      ML + "platelet-tests/"),
    ("hematocrit",     ML + "hematocrit-test/"),
    ("creatinine",     ML + "creatinine-test/"),
    ("urea_bun",       ML + "bun-blood-urea-nitrogen/"),
    ("kidney_function", ML + "kidney-function-tests/"),
    ("cholesterol",    ML + "cholesterol-levels/"),
    ("triglycerides",  ML + "triglycerides-test/"),
    ("tsh",            ML + "tsh-thyroid-stimulating-hormone-test/"),
    ("hba1c",          ML + "hemoglobin-a1c-hba1c-test/"),
    ("glucose",        ML + "blood-glucose-test/"),
    ("alt_sgpt",       ML + "alt-blood-test/"),
    ("ast_sgot",       ML + "ast-test/"),
    ("bilirubin",      ML + "bilirubin-blood-test/"),
    ("albumin",        ML + "albumin-blood-test/"),
    ("liver_function", ML + "liver-function-tests/"),
    ("sodium",         ML + "sodium-blood-test/"),
    ("potassium",      ML + "potassium-blood-test/"),
    ("calcium",        ML + "calcium-blood-test/"),
    ("chloride",       ML + "chloride-blood-test/"),
    ("electrolytes",   ML + "electrolyte-panel/"),
    ("ferritin",       ML + "ferritin-blood-test/"),
    ("iron",           ML + "iron-tests/"),
    ("vitamin_d",      ML + "vitamin-d-test/"),
    ("vitamin_b12",    ML + "vitamin-b-test/"),
    ("uric_acid",      ML + "uric-acid-test/"),
    ("crp",            ML + "c-reactive-protein-crp-test/"),
    ("urinalysis",     ML + "urinalysis/"),
    ("basic_metabolic_panel", ML + "basic-metabolic-panel/"),
    # WHO ke 2 fact sheets (anemia aur diabetes ka background)
    ("who_anaemia",    "https://www.who.int/news-room/fact-sheets/detail/anaemia"),
    ("who_diabetes",   "https://www.who.int/news-room/fact-sheets/detail/diabetes"),
]

# Website ko lagna chahiye ki hum normal browser hain, isliye User-Agent bhejte hain
HEADERS = {"User-Agent": "Mozilla/5.0 (Educational project: Medical Report Analyzer)"}


def fetch_page(url):
    """URL se HTML download karke text return karta hai."""
    response = requests.get(url, headers=HEADERS, timeout=20)
    response.raise_for_status()      # 404/500 aaye to error uthao
    return response.text


def extract_text(html):
    """HTML se title aur saaf padhne layak text nikalta hai."""
    soup = BeautifulSoup(html, "html.parser")

    # Page ka title (h1) pehle nikal lo
    h1 = soup.find("h1")
    title = h1.get_text(strip=True) if h1 else "Untitled"

    # Faltu hisse hata do (menu, footer, scripts, etc.)
    for tag in soup(["script", "style", "nav", "footer", "header", "form", "aside"]):
        tag.decompose()

    # Main content dhundo; na mile to poori body le lo
    main = soup.find("article") or soup.find(id="mplus-content") \
        or soup.find("main") or soup.body

    # Headings, paragraphs aur list items ka text jama karo
    lines = []
    seen = set()                     # same line dobara na aaye
    for element in main.find_all(["h2", "h3", "p", "li"]):
        text = element.get_text(" ", strip=True)
        text = re.sub(r"\s+", " ", text)
        if len(text) > 1 and text not in seen:
            seen.add(text)
            lines.append(text)

    return title, "\n".join(lines)


def save_document(term, title, url, text):
    """Text ko .txt file mein save karta hai, upar source URL ke saath."""
    path = RAW_DIR / f"{term}.txt"
    content = (
        f"SOURCE_URL: {url}\n"
        f"TITLE: {title}\n"
        f"TERM: {term}\n"
        f"---\n"
        f"{text}\n"
    )
    path.write_text(content, encoding="utf-8")
    return path


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    saved = 0
    skipped = []

    for term, url in PAGES:
        try:
            html = fetch_page(url)
            title, text = extract_text(html)

            # Bahut chhota text matlab page sahi se nahi mila
            if len(text) < 300:
                print(f"SKIP  {term}: text bahut chhota hai")
                skipped.append(term)
                continue

            save_document(term, title, url, text)
            saved += 1
            print(f"OK    {term}: {len(text)} characters")

        except requests.RequestException as error:
            print(f"SKIP  {term}: {error}")
            skipped.append(term)

        time.sleep(1)    # website par load na pade, isliye 1 second ruko

    print("\n---------------------------------")
    print(f"Total saved: {saved} / {len(PAGES)}")
    if skipped:
        print("Skipped:", ", ".join(skipped))


if __name__ == "__main__":
    main()