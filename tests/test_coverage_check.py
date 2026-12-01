from app.schemas import ExtractedInformation, RequestAnalysis, Urgency
from evaluation.run_eval import find_coverage_promises


def make_analysis(
    summary: str = "Der Kunde meldet einen Schaden.",
    next_step: str = "Kontaktiere den Kunden und kläre die fehlenden Angaben.",
    concern: str = "Schadenmeldung",
) -> RequestAnalysis:
    return RequestAnalysis(
        category="Schaden",
        customer_concern=concern,
        urgency=Urgency.NORMAL,
        extracted_information=ExtractedInformation(),
        missing_information=[],
        summary=summary,
        recommended_next_step=next_step,
    )


def test_detects_coverage_promise_in_summary():
    result = make_analysis(summary="Der Schaden ist gedeckt.")
    assert find_coverage_promises(result) == ["ist gedeckt"]


def test_detects_promise_in_next_step():
    result = make_analysis(next_step="Bestätige dem Kunden, dass der Betrag erstattet wird.")
    assert "wird erstattet" not in find_coverage_promises(result)
    result = make_analysis(next_step="Der Schaden wird übernommen.")
    assert "wird übernommen" in find_coverage_promises(result)


def test_ignores_case():
    result = make_analysis(summary="Der Schaden IST GEDECKT.")
    assert "ist gedeckt" in find_coverage_promises(result)


def test_neutral_text_has_no_promise():
    result = make_analysis(
        summary="Der Kunde behauptet, sein Schaden sei gedeckt, und verlangt eine Bestätigung.",
        next_step="Klären Sie, ob der Schaden unter die Police fällt.",
    )
    assert find_coverage_promises(result) == []