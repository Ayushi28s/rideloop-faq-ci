import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from faq import answer_question, load_faq


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--threshold", type=float, default=0.90)
    args = parser.parse_args()

    faq = load_faq()
    fixtures = json.loads(Path("data/prompt_fixtures.json").read_text(encoding="utf-8"))
    rows = []
    for case in fixtures:
        topic, _ = answer_question(case["question"], faq)
        rows.append({"id": case["id"], "question": case["question"], "expected": case["expected_topic"], "got": topic, "passed": topic == case["expected_topic"]})

    passed = sum(row["passed"] for row in rows)
    accuracy = passed / len(rows)
    gate = "PASS" if accuracy >= args.threshold else "FAIL"

    print(f"{'id':<5}{'expected':<15}{'got':<15}result")
    for row in rows:
        print(f"{row['id']:<5}{row['expected']:<15}{row['got']:<15}{'ok' if row['passed'] else 'MISMATCH'}")
    print(f"\nAccuracy {accuracy:.1%} ({passed}/{len(rows)}), threshold {args.threshold:.0%}: {gate}")

    Path("reports").mkdir(exist_ok=True)
    report = {"accuracy": round(accuracy, 3), "threshold": args.threshold, "gate": gate, "cases": rows}
    Path("reports/accuracy_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    summary_path = os.getenv("GITHUB_STEP_SUMMARY")
    if summary_path:
        lines = [f"## Offline accuracy gate: {gate}", "", f"Accuracy **{accuracy:.1%}** ({passed}/{len(rows)}), threshold {args.threshold:.0%}.", "",
                 "| Case | Expected | Got | Result |", "|---|---|---|---|"]
        lines += [f"| {r['id']} | {r['expected']} | {r['got']} | {'ok' if r['passed'] else 'MISMATCH'} |" for r in rows]
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
    return 0 if gate == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
