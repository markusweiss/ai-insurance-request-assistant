from app.schemas import ExtractedInformation, RequestAnalysis, RequestAnalysisInput, Urgency
from app.services.clarifier import build_clarification_input


def make_analysis(policy_number: str | None, missing: list[str]) -> RequestAnalysis:
    return RequestAnalysis(
        category="Vertragsverwaltung",
        customer_concern="Fehlende Unterlagen",
        urgency=Urgency.NORMAL,
        extracted_information=ExtractedInformation(policy_number=policy_number),
        missing_information=missing,
        summary="Der Kunde vermisst Unterlagen.",
        recommended_next_step="Kunde kontaktieren.",
    )


def make_request() -> RequestAnalysisInput:
    return RequestAnalysisInput(
        subject="Unterlagen", message="Ich habe noch keine Unterlagen erhalten."
    )


def test_includes_missing_items():
    text = build_clarification_input(make_request(), make_analysis("VN-1", ["Schadenzeitpunkt"]))
    assert "- Schadenzeitpunkt" in text


def test_adds_policy_number_when_missing():
    text = build_clarification_input(make_request(), make_analysis(None, ["Schadenzeitpunkt"]))
    assert "- Vertragsnummer" in text


def test_does_not_duplicate_policy_number_request():
    text = build_clarification_input(
        make_request(), make_analysis(None, ["Versicherungsnummer oder Produktname"])
    )
    assert "- Vertragsnummer" not in text


def test_no_policy_number_request_when_present():
    text = build_clarification_input(make_request(), make_analysis("VN-1", ["Schadenzeitpunkt"]))
    assert "- Vertragsnummer" not in text