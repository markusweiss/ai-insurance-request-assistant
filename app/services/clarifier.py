from mistralai.client import Mistral

from app.config import settings
from app.prompts import CLARIFICATION_PROMPT
from app.schemas import ClarificationDraft, RequestAnalysis, RequestAnalysisInput


# Builds the model input from the request and the items still missing.
def build_clarification_input(
    request: RequestAnalysisInput, analysis: RequestAnalysis
) -> str:
    missing = list(analysis.missing_information)

    # The policy number is a fixed rule of the triage, so make sure it is asked for.
    if not analysis.extracted_information.policy_number and not any(
        "nummer" in item.lower() for item in missing
    ):
        missing.insert(0, "Vertragsnummer")

    lines = [
        f"Betreff: {request.subject or '(nicht angegeben)'}",
        f"Kundennachricht:\n{request.message}",
        "Fehlende Angaben:",
        *[f"- {item}" for item in missing],
    ]
    return "\n".join(lines)


# Drafts a clarification message using the Mistral AI API.
class MistralClarifier:

    # Initializes the Mistral API client.
    def __init__(self) -> None:
        if not settings.mistral_api_key:
            raise RuntimeError("MISTRAL_API_KEY fehlt. Bitte .env konfigurieren.")

        self.client = Mistral(api_key=settings.mistral_api_key)

    # Creates a draft that a human reviews before anything is sent.
    def draft(
        self, request: RequestAnalysisInput, analysis: RequestAnalysis
    ) -> ClarificationDraft:
        response = self.client.chat.parse(
            model=settings.mistral_model,
            messages=[
                {"role": "system", "content": CLARIFICATION_PROMPT},
                {"role": "user", "content": build_clarification_input(request, analysis)},
            ],
            response_format=ClarificationDraft,
            temperature=0.2,  # Slight variation is fine for wording.
        )

        parsed = response.choices[0].message.parsed

        if parsed is None:
            raise RuntimeError("Mistral returned no structured draft.")

        # Rebuild the draft so the review note always comes from the code.
        return ClarificationDraft(subject=parsed.subject, body=parsed.body)