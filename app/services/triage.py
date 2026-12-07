from app.schemas import RequestAnalysis, TriageResult, TriageStatus


# Derives the processing state from the analysis using fixed rules.
def triage(analysis: RequestAnalysis) -> TriageResult:
    reasons: list[str] = []

    if not analysis.extracted_information.policy_number:
        reasons.append("Vertragsnummer fehlt.")

    if analysis.missing_information:
        reasons.append(
            "Fehlende Angaben laut Analyse: " + "; ".join(analysis.missing_information)
        )

    status = TriageStatus.CLARIFICATION_NEEDED if reasons else TriageStatus.READY

    return TriageResult(
        status=status,
        priority=analysis.urgency,
        reasons=reasons,
    )