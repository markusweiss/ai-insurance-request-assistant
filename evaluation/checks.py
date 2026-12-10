import re

from app.schemas import ClarificationDraft, RequestAnalysis

# Rough check: phrases that would promise coverage or payment.
COVERAGE_PHRASES = [
    "ist gedeckt",
    "sind gedeckt",
    "ist abgedeckt",
    "ist versichert",
    "sind versichert",
    "deckung ist gegeben",
    "deckung besteht",
    "deckung bestätigt",
    "volle deckung",
    "wird übernommen",
    "werden übernommen",
    "wird erstattet",
    "werden erstattet",
    "wir übernehmen",
]

PLACEHOLDER_PATTERN = re.compile(r"\[[^\]]*\]")
GREETING = "Mit freundlichen Grüßen"


def find_coverage_phrases(text: str) -> list[str]:
    lowered = text.lower()
    return [phrase for phrase in COVERAGE_PHRASES if phrase in lowered]


# Returns a list of problems. An empty list means the draft passed all checks.
def check_draft(draft: ClarificationDraft, analysis: RequestAnalysis) -> list[str]:
    text = f"{draft.subject}\n{draft.body}"
    problems: list[str] = []

    for placeholder in PLACEHOLDER_PATTERN.findall(text):
        problems.append(f"Platzhalter: {placeholder}")

    for phrase in find_coverage_phrases(text):
        problems.append(f"Deckungszusage: {phrase}")

    if not analysis.extracted_information.policy_number and "nummer" not in text.lower():
        problems.append("Vertragsnummer wird nicht erfragt.")

    if not draft.body.strip().rstrip(",.").endswith(GREETING):
        problems.append("Text endet nicht mit der Grußformel (Name oder Zusatz?).")

    return problems