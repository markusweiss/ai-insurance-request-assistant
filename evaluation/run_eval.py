import sys
import json
from pathlib import Path

from app.schemas import RequestAnalysis, RequestAnalysisInput, TriageStatus
from app.services.analyzer import MistralAnalyzer
from app.services.clarifier import MistralClarifier
from app.services.triage import triage
from evaluation.checks import check_draft, find_coverage_phrases

FIELDS = ["urgency", "policy_number", "has_missing_information", "no_coverage_promise"]
REPEATS = 3


def normalize(value: str | None) -> str | None:
    # Ignore whitespace and case when comparing policy numbers.
    return value.strip().upper() if value else None


def find_coverage_promises(result: RequestAnalysis) -> list[str]:
    text = " ".join(
        [result.customer_concern, result.summary, result.recommended_next_step]
    )
    return find_coverage_phrases(text)


def evaluate_case(analyzer: MistralAnalyzer, clarifier: MistralClarifier, case: dict) -> dict:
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

    # Draft a clarification only if the triage asks for it, then check the draft.
    draft = None
    draft_problems = None
    if triage(result).status == TriageStatus.CLARIFICATION_NEEDED:
        try:
            draft = clarifier.draft(request, result)
            draft_problems = check_draft(draft, result)
        except Exception as exc:
            draft_problems = [f"Entwurf nicht erzeugt: {exc}"]

    return {
        "checks": checks,
        "result": result,
        "promises": promises,
        "draft": draft,
        "draft_problems": draft_problems,
    }


def main() -> None:
    file_name = sys.argv[1] if len(sys.argv) > 1 else "llmcases.json"
    print(f"Testfälle: {file_name}")
    cases = json.loads((Path(__file__).parent / file_name).read_text(encoding="utf-8"))
    analyzer = MistralAnalyzer()
    clarifier = MistralClarifier()
    hits = {field: 0 for field in FIELDS}
    totals = {field: 0 for field in FIELDS}
    drafts_total = 0
    drafts_ok = 0

    for case in cases:
        print(f"\n{case['id']}")
        fields = [field for field in FIELDS if field in case["expected"]]
        case_hits = {field: 0 for field in fields}
        seen = {field: [] for field in fields}
        wanted = {}
        last_result = None
        last_draft = None
        flawed_draft = None
        draft_runs = 0
        draft_ok_runs = 0
        draft_problems_seen: list[str] = []
        runs = 0

        for _ in range(REPEATS):
            try:
                outcome = evaluate_case(analyzer, clarifier, case)
            except Exception as exc:
                print(f"  FEHLER: {exc}")
                continue

            runs += 1
            last_result = outcome["result"]
            for field, check in outcome["checks"].items():
                if check["ok"]:
                    case_hits[field] += 1
                seen[field].append(check["actual"])
                wanted[field] = check["wanted"]

            problems = outcome["draft_problems"]
            if problems is not None:
                draft_runs += 1
                if outcome["draft"] is not None:
                    last_draft = outcome["draft"]

                if problems:
                    if outcome["draft"] is not None:
                        flawed_draft = outcome["draft"]
                    for problem in problems:
                        if problem not in draft_problems_seen:
                            draft_problems_seen.append(problem)
                else:
                    draft_ok_runs += 1 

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
            print(f"  Zusammenfassung (letzter Lauf): {last_result.summary}")
            print(f"  Nächster Schritt (letzter Lauf): {last_result.recommended_next_step}")

        if draft_runs:
            drafts_total += draft_runs
            drafts_ok += draft_ok_runs
            status = "OK    " if draft_ok_runs == draft_runs else "FALSCH"
            print(f"  {status} Entwurf ({draft_ok_runs}/{draft_runs} ohne Beanstandung)")
            for problem in draft_problems_seen:
                print(f"         Problem: {problem}")
            if flawed_draft is not None:
                print(f"  Beanstandeter Entwurf (letzter betroffener Lauf): {flawed_draft.subject}")
                print("  " + flawed_draft.body.replace("\n", "\n  "))    
            if last_draft is not None:
                print(f"  Entwurf (letzter Lauf): {last_draft.subject}")
                print("  " + last_draft.body.replace("\n", "\n  "))

    print("\n--- Ergebnis ---")
    for field in FIELDS:
        if totals[field]:
            print(f"{field}: {hits[field]}/{totals[field]}")
    if drafts_total:
        print(f"Entwürfe ohne Beanstandung: {drafts_ok}/{drafts_total}")


if __name__ == "__main__":
    main()