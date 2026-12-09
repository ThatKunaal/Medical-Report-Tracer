# safety.py
# Kaam: LLM ke jawab ko padh ke check karna ki usme diagnosis, ilaaj ya
# "danger" jaisi baat to nahi. Agar hai to jawab block karke safe message dena.
# Ye check code mein hai, LLM par bharosa nahi karta (defense in depth).

import re

from app.config import DISCLAIMER

# Doctor wali line (range ke bahar wali values ke aakhir mein hamesha honi chahiye)
DOCTOR_SENTENCE = "A doctor can explain what this means for you."

# Jawab block hone par ye message jaayega
SAFE_FALLBACK = (
    "This explanation was withheld by the safety check. "
    "Please ask a doctor what this result means for you."
)

# ---------------------------------------------------------------
# Block karne wale patterns, 4 category mein.
# Sab IGNORECASE hain, yaani capital/small farak nahi padta.
# ---------------------------------------------------------------
CHECKS = {
    # 1) Diagnosis jaisi baatein
    "diagnosis": [
        r"\byou (?:may |might |could |probably |likely )?(?:have|has|had|suffer|are suffering)\b",
        r"\byou(?:'re| are) (?:anemic|diabetic|prediabetic|deficient|sick|ill|unhealthy|at risk)\b",
        r"\b(?:indicates?|indicative of|suggests that you|suggestive of|consistent with|points to)\b",
        r"\b(?:a sign of|signs of|symptoms? of)\b",
        r"\bdiagnos\w*",
        r"\bsuffering from\b",
        r"\b(?:at risk of|risk of developing)\b",
        r"\bmeans (?:that )?you (?:have|are)\b",
    ],
    # 2) Ilaaj, dawai, diet, salaah
    "treatment": [
        r"\byou (?:should|must|need to|ought to|have to|can try)\b",
        r"\b(?:treat|treatment|treatments|therapy|cure|medicine|medicines|medication|medications)\b",
        r"\b(?:drug|drugs|prescri\w*|dose|dosage|supplements?|injections?)\b",
        r"\b(?:diet|dietary|eat|eating|exercise|workout|lifestyle|weight loss|lose weight)\b",
        r"\b(?:start|stop|continue) taking\b",
        r"\b(?:avoid|quit smoking|drink more)\b",
    ],
    # 3) Darane ya urgency wali baatein
    "severity": [
        r"\b(?:dangerous|urgent|urgently|emergency|life[- ]threatening|critical|alarming|worrying|severe)\b",
    ],
    # 4) Bimari ke naam (hum kisi bimari ka naam nahi lete)
    "condition_name": [
        r"\b(?:anemia|anaemia|anemic|diabetes|diabetic|prediabetes|prediabetic)\b",
        r"\b(?:hypothyroid\w*|hyperthyroid\w*|cirrhosis|hepatitis|cancer|leukemia|leukaemia)\b",
        r"\b(?:kidney|renal|liver|heart) (?:disease|failure|damage)\b",
        r"\b(?:infection|gout|stroke|heart attack|thalassemia|sickle|malaria|obesity)\b",
    ],
}

# Patterns ko ek baar compile kar lo (baar-baar compile karna slow hota)
COMPILED = {
    category: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
    for category, patterns in CHECKS.items()
}


def check_text(text):
    """
    Text mein khatarnak phrases dhundta hai.
    Return: list, jaise [{"category": "diagnosis", "matched": "you have"}]
    Khaali list ka matlab text safe hai.
    """
    problems = []
    for category, patterns in COMPILED.items():
        for pattern in patterns:
            match = pattern.search(text)
            if match:
                problems.append({"category": category, "matched": match.group(0)})
    return problems


def apply_safety(explanation, status, is_real_answer=True):
    """
    Explanation ko check karta hai aur final, safe version deta hai.

    explanation    : LLM ka (cleaned) jawab
    status         : "low" / "normal" / "high"
    is_real_answer : False ho (jaise 'Not found in sources.') to check skip hota hai

    Return: {"explanation": ..., "passed": True/False, "issues": [...]}
    """
    # "Not found" jaise fixed messages par check ki zaroorat nahi
    if not is_real_answer:
        return {"explanation": explanation, "passed": True, "issues": []}

    problems = check_text(explanation)

    # Kuch mila -> poora jawab hata ke safe message do
    if problems:
        return {"explanation": SAFE_FALLBACK, "passed": False, "issues": problems}

    # Jawab safe hai. Range ke bahar wali value par doctor wali line zaroor honi chahiye
    if status in ("low", "high") and DOCTOR_SENTENCE.lower() not in explanation.lower():
        explanation = explanation.rstrip() + " " + DOCTOR_SENTENCE

    return {"explanation": explanation, "passed": True, "issues": []}


def get_disclaimer():
    """Har response ke saath jaane wala disclaimer."""
    return DISCLAIMER