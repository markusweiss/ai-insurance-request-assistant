from fastapi.testclient import TestClient

from app import main
from app.schemas import ClarificationDraft, ExtractedInformation, RequestAnalysis, Urgency

PAYLOAD = {
    "subject": "Fehlende Unterlagen",
    "message": "Ich habe meine Vertragsunterlagen noch nicht erhalten.",
}


def make_analysis(policy_number: str | None) -> RequestAnalysis:
    return RequestAnalysis(
        category="Vertragsverwaltung",
        customer_concern="Fehlende Unterlagen",
        urgency=Urgency.NORMAL,
        extracted_information=ExtractedInformation(policy_number=policy_number),
        missing_information=[],
        summary="Der Kunde vermisst Unterlagen.",
        recommended_next_step="Kunde kontaktieren.",
    )


class FakeAnalyzerWithoutPolicy:
    def analyze(self, request):
        return make_analysis(None)


class FakeAnalyzerComplete:
    def analyze(self, request):
        return make_analysis("VN-100234")


class FakeClarifier:
    def draft(self, request, analysis):
        return ClarificationDraft(subject="Rückfrage", body="Bitte nennen Sie Ihre Vertragsnummer.")


class FailingClarifier:
    def draft(self, request, analysis):
        raise RuntimeError("model unavailable")


class ForbiddenClarifier:
    def draft(self, request, analysis):
        raise AssertionError("clarifier must not be called")


def test_draft_is_included_when_clarification_needed(monkeypatch):
    monkeypatch.setattr(main, "MistralAnalyzer", FakeAnalyzerWithoutPolicy)
    monkeypatch.setattr(main, "MistralClarifier", FakeClarifier)

    data = TestClient(main.app).post("/api/v1/requests/analyze", json=PAYLOAD).json()

    assert data["triage"]["status"] == "clarification_needed"
    assert data["clarification_draft"]["subject"] == "Rückfrage"


def test_analysis_survives_clarifier_failure(monkeypatch):
    monkeypatch.setattr(main, "MistralAnalyzer", FakeAnalyzerWithoutPolicy)
    monkeypatch.setattr(main, "MistralClarifier", FailingClarifier)

    response = TestClient(main.app).post("/api/v1/requests/analyze", json=PAYLOAD)

    assert response.status_code == 200
    assert response.json()["clarification_draft"] is None


def test_no_draft_when_request_is_complete(monkeypatch):
    monkeypatch.setattr(main, "MistralAnalyzer", FakeAnalyzerComplete)
    monkeypatch.setattr(main, "MistralClarifier", ForbiddenClarifier)

    data = TestClient(main.app).post("/api/v1/requests/analyze", json=PAYLOAD).json()

    assert data["triage"]["status"] == "ready_for_processing"
    assert data["clarification_draft"] is None