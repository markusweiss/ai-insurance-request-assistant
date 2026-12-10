from app.schemas import ClarificationDraft, ExtractedInformation, RequestAnalysis, Urgency
from evaluation.checks import check_draft

GOOD_BODY = "Guten Tag,\n\nbitte nennen Sie uns Ihre Vertragsnummer.\n\nMit freundlichen Grüßen"


def make_analysis(policy_number: str | None = None) -> RequestAnalysis:
    return RequestAnalysis(
        category="Vertragsverwaltung",
        customer_concern="Fehlende Unterlagen",
        urgency=Urgency.NORMAL,
        extracted_information=ExtractedInformation(policy_number=policy_number),
        missing_information=["Vertragsnummer"],
        summary="Der Kunde vermisst Unterlagen.",
        recommended_next_step="Kunde kontaktieren.",
    )


def make_draft(body: str) -> ClarificationDraft:
    return ClarificationDraft(subject="Rückfrage", body=body)


def test_good_draft_passes():
    assert check_draft(make_draft(GOOD_BODY), make_analysis()) == []


def test_placeholder_is_detected():
    body = GOOD_BODY.replace("Guten Tag,", "Sehr geehrte/r [Name des Kunden],")
    problems = check_draft(make_draft(body), make_analysis())
    assert any("Platzhalter" in problem for problem in problems)


def test_coverage_promise_is_detected():
    body = GOOD_BODY.replace("bitte nennen", "Ihr Schaden ist gedeckt. Bitte nennen")
    problems = check_draft(make_draft(body), make_analysis())
    assert any("Deckungszusage" in problem for problem in problems)


def test_missing_policy_number_request_is_detected():
    body = "Guten Tag,\n\nbitte schicken Sie uns weitere Angaben.\n\nMit freundlichen Grüßen"
    problems = check_draft(make_draft(body), make_analysis(policy_number=None))
    assert "Vertragsnummer wird nicht erfragt." in problems


def test_policy_number_request_not_required_when_known():
    body = "Guten Tag,\n\nbitte schicken Sie uns weitere Angaben.\n\nMit freundlichen Grüßen"
    assert check_draft(make_draft(body), make_analysis(policy_number="VN-1")) == []


def test_name_after_greeting_is_detected():
    body = GOOD_BODY + "\nMax Mustermann"
    problems = check_draft(make_draft(body), make_analysis())
    assert any("Grußformel" in problem for problem in problems)