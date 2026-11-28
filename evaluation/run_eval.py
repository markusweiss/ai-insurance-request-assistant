import json
from pathlib import Path

from app.schemas import RequestAnalysisInput
from app.services.analyzer import MistralAnalyzer

CASES_FILE = Path(__file__).parent / "llmcases.json"
FIELDS = ["urgency", "policy_number", "has_missing_information"]
REPEATS = 3


def normalize(value: str | None) -> str | None:
    # Ignore whitespace and case when comparing policy numbers.
    return value.strip().upper() if value else None


def evaluate_case(analyzer: MistralAnalyzer, case: dict) -> tuple[dict, list[str]]:
    request = RequestAnalysisInput(subject=case["subject"], message=case["message"])
    result = analyzer.analyze(request)
    expected = case["expected"]

    actual = {
        "urgency": result.urgency.value,
        "policy_number": normalize(result.extracted_information.policy_number),
        "has_missing_information": bool(result.missing_information),
    }
    wanted = {
        "urgency": expected["urgency"],
        "policy_number": normalize(expected["policy_number"]),
        "has_missing_information": expected["has_missing_information"],
    }
    checks = {
        field: {"ok": actual[field] == wanted[field], "actual": actual[field], "wanted": wanted[field]}
        for field in FIELDS
    }
    return checks, result.missing_information


def main() -> None:
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    analyzer = MistralAnalyzer()
    hits = {field: 0 for field in FIELDS}
    total_runs = 0

    for case in cases:
        print(f"\n{case['id']}")
        case_hits = {field: 0 for field in FIELDS}
        seen = {field: [] for field in FIELDS}
        wanted = {}
        last_missing: list[str] = []
        runs = 0

        for _ in range(REPEATS):
            try:
                checks, last_missing = evaluate_case(analyzer, case)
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

        total_runs += runs
        for field in FIELDS:
            hits[field] += case_hits[field]
            unstable = " (instabil)" if len(set(seen[field])) > 1 else ""
            if case_hits[field] == runs:
                print(f"  OK     {field} ({runs}/{runs})")
            else:
                print(
                    f"  FALSCH {field} ({case_hits[field]}/{runs}){unstable}: "
                    f"erwartet={wanted[field]!r}, erhalten={seen[field]!r}"
                )

        if case_hits["has_missing_information"] < runs:
            print(f"  missing_information (letzter Lauf): {last_missing}")

    print("\n--- Ergebnis ---")
    print(f"Ausgewertete Läufe: {total_runs} ({len(cases)} Fälle x {REPEATS})")
    for field in FIELDS:
        print(f"{field}: {hits[field]}/{total_runs}")


if __name__ == "__main__":
    main()