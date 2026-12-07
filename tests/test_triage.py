from app.schemas import ExtractedInformation, RequestAnalysis, TriageStatus, Urgency
from app.services.triage import triage


def make_analysis(
    policy_number: str | None = "VN-100234",
    missing: list[str] | None = None,
    urgency: Urgency = Urgency.NORMAL,
) -> RequestAnalysis:
    return RequestAnalysis(
        category="Vertragsverwaltung",
        customer_concern="Adressänderung",
        urgency=urgency,
        extracted_information=ExtractedInformation(policy_number=policy_number),
        missing_information=missing or [],
        summary="Der Kunde meldet eine Adressänderung.",
        recommended_next_step="Adresse im System aktualisieren.",
    )


def test_complete_request_is_ready():
    result = triage(make_analysis())
    assert result.status == TriageStatus.READY
    assert result.reasons == []


def test_missing_policy_number_needs_clarification():
    result = triage(make_analysis(policy_number=None))
    assert result.status == TriageStatus.CLARIFICATION_NEEDED
    assert "Vertragsnummer fehlt." in result.reasons


def test_reported_missing_information_needs_clarification():
    result = triage(make_analysis(missing=["Schadenzeitpunkt"]))
    assert result.status == TriageStatus.CLARIFICATION_NEEDED
    assert any("Schadenzeitpunkt" in reason for reason in result.reasons)


def test_priority_follows_urgency():
    result = triage(make_analysis(urgency=Urgency.HIGH))
    assert result.priority == Urgency.HIGH