import json
import sys
from pathlib import Path


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8")), None
    except (OSError, ValueError) as error:
        return None, f"{path}: cannot read as JSON ({error})"


def main():
    problems = []
    faq, error = load("data/faq.json")
    problems += [error] if error else []
    fixtures, error = load("data/prompt_fixtures.json")
    problems += [error] if error else []

    topics = set()
    for index, entry in enumerate(faq or []):
        for key in ("topic", "keywords", "answer"):
            if key not in entry:
                problems.append(f"data/faq.json entry {index}: missing '{key}'")
        if isinstance(entry.get("keywords"), list) and not entry["keywords"]:
            problems.append(f"data/faq.json entry {index}: keywords is empty")
        topics.add(entry.get("topic"))

    seen = set()
    for index, case in enumerate(fixtures or []):
        for key in ("id", "question", "expected_topic"):
            if key not in case:
                problems.append(f"data/prompt_fixtures.json entry {index}: missing '{key}'")
        if case.get("id") in seen:
            problems.append(f"data/prompt_fixtures.json: duplicate id {case.get('id')}")
        seen.add(case.get("id"))
        if case.get("expected_topic") not in topics:
            problems.append(f"data/prompt_fixtures.json {case.get('id')}: unknown topic '{case.get('expected_topic')}'")

    if problems:
        print("JSON validation FAILED")
        for problem in problems:
            print(" -", problem)
        return 1
    print(f"JSON validation passed: {len(faq)} FAQ entries, {len(fixtures)} fixtures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
