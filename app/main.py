from fastapi import FastAPI, HTTPException

from app.schemas import RequestAnalysisInput, RequestAnalysisOutput, TriageStatus
from app.services.analyzer import MistralAnalyzer
from app.services.clarifier import MistralClarifier
from app.services.triage import triage as run_triage


# Initializes the FastAPI application.
app = FastAPI(
    title="AI Insurance Request Assistant",
    description="Portfolio prototype for the pre-qualification of fictional insurance service requests.",
    version="0.1.0",
)


# Provides a health check endpoint to verify API availability.
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# Analyzes an incoming customer request using the AI service.
@app.post("/api/v1/requests/analyze", response_model=RequestAnalysisOutput)
def analyze_request(payload: RequestAnalysisInput) -> RequestAnalysisOutput:
    try:
        # Run the request analysis and derive the rule-based triage result.
        analysis = MistralAnalyzer().analyze(payload)
        triage_result = run_triage(analysis)

    except Exception as exc:
        # Return a gateway error if the AI service fails.
        # In production, log a correlation ID and sanitized error details.
        raise HTTPException(
            status_code=502,
            detail="The request could not currently be analyzed by the AI service.",
        ) from exc

    # Draft a clarification message only if the triage asks for it.
    draft = None
    if triage_result.status == TriageStatus.CLARIFICATION_NEEDED:
        try:
            draft = MistralClarifier().draft(payload, analysis)
        except Exception:
            # The draft is optional. The analysis is still returned without it.
            # In production, log a correlation ID and sanitized error details.
            draft = None

    return RequestAnalysisOutput(
        analysis=analysis,
        triage=triage_result,
        clarification_draft=draft,
    )