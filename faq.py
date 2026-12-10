import json
from pathlib import Path

FAQ_PATH = Path(__file__).parent / "data" / "faq.json"
FALLBACK = "Sorry, I could not find that in the rental FAQ. Please contact RideLoop support."


def load_faq(path=FAQ_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def answer_question(question, faq=None):
    """Return (topic, answer). The topic with the most keyword matches wins."""
    faq = faq if faq is not None else load_faq()
    text = question.lower()
    best_topic, best_answer, best_hits = "unknown", FALLBACK, 0
    for entry in faq:
        hits = sum(1 for keyword in entry["keywords"] if keyword in text)
        if hits > best_hits:
            best_topic, best_answer, best_hits = entry["topic"], entry["answer"], hits
    return best_topic, best_answer
