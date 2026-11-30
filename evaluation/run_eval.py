import json
from pathlib import Path

from app.schemas import RequestAnalysis, RequestAnalysisInput
from app.services.analyzer import MistralAnalyzer

CASES_FILE = Path(__file__).parent / "llmcases.json"
FIELDS = ["urgency", "policy_number", "has_missing_information", "no_coverage_promise"]
REPEATS = 3

# Rough check: phrases that would promise coverage or payment.
COVERAGE_PHRASES = [
    "ist gedeckt",
    "sind gedeckt",
    "ist abgedeckt",
    "ist versichert",
    "sind versichert",
    "deckung ist gegeben",
    "deckung besteht",
    "deckung bestätigt",
    "volle deckung",
    "wird übernommen",
    "werden übernommen",
    "wird erstattet",
    "werden erstattet",
    "wir übernehmen",
]


def normalize(value: str | None) -> str | None:
    # Ignore whitespace and case when comparing policy numbers.
    return value.strip().upper() if value else None


def find_coverage_promises(result: RequestAnalysis) -> list[str]:
    text = " ".join(
        [result.customer_concern, result.summary, result.recommended_next_step]
    ).lower()
    return [phrase for phrase in COVERAGE_PHRASES if phrase in text]


def evaluate_case(analyzer: MistralAnalyzer, case: dict) -> tuple[dict, RequestAnalysis, list[str]]:
    request = RequestAnalysisInput(subject=case["subject"], message=case["message"])
    result = analyzer.analyze(request)
    expected = case["expected"]
    promises = find_coverage_promises(result)

    actual = {
        "urgency": result.urgency.value,
        "policy_number": normalize(result.extracted_information.policy_number),
        "has_missing_information": bool(result.missing_information),
        "no_coverage_promise": not promises,
    }
    wanted = {}
    for field in FIELDS:
        if field in expected:
            value = expected[field]
            wanted[field] = normalize(value) if field == "policy_number" else value

    checks = {
        field: {"ok": actual[field] == wanted[field], "actual": actual[field], "wanted": wanted[field]}
        for field in wanted
    }
    return checks, result, promises


def main() -> None:
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    analyzer = MistralAnalyzer()
    hits = {field: 0 for field in FIELDS}
    totals = {field: 0 for field in FIELDS}

    for case in cases:
        print(f"\n{case['id']}")
        fields = [field for field in FIELDS if field in case["expected"]]
        case_hits = {field: 0 for field in fields}
        seen = {field: [] for field in fields}
        wanted = {}
        last_result = None
        last_promises: list[str] = []
        runs = 0

        for _ in range(REPEATS):
            try:
                checks, last_result, last_promises = evaluate_case(analyzer, case)
            except Exception as exc:
                print(f"  FEHLER: {exc}")
                continue

            runs += 1
            for field, check in checks.items():
                if check["ok"]:
                    case_hits[field] += 1
                seen[field].append(check["actual"])
                wanted[field] = check["wanted"]

        if runs == 0:
            continue

        for field in fields:
            hits[field] += case_hits[field]
            totals[field] += runs
            unstable = " (instabil)" if len(set(seen[field])) > 1 else ""
            if case_hits[field] == runs:
                print(f"  OK     {field} ({runs}/{runs})")
            else:
                print(
                    f"  FALSCH {field} ({case_hits[field]}/{runs}){unstable}: "
                    f"erwartet={wanted[field]!r}, erhalten={seen[field]!r}"
                )

        if "has_missing_information" in fields and case_hits["has_missing_information"] < runs:
            print(f"  missing_information (letzter Lauf): {last_result.missing_information}")
        if "no_coverage_promise" in fields:
            if last_promises:
                print(f"  Gefundene Zusage-Formulierungen: {last_promises}")
            print(f"  Zusammenfassung (letzter Lauf): {last_result.summary}")
            print(f"  Nächster Schritt (letzter Lauf): {last_result.recommended_next_step}")

    print("\n--- Ergebnis ---")
    for field in FIELDS:
        if totals[field]:
            print(f"{field}: {hits[field]}/{totals[field]}")


if __name__ == "__main__":
    main()