from langgraph.types import interrupt
from app.state import MedicalState


def _normalize_physician_review(value) -> str:
    if isinstance(value, dict):
        return str(
            value.get("treatment")
            or value.get("conduct")
            or value.get("answer")
            or value.get("content")
            or ""
        ).strip()
    return str(value).strip()


def physician_review_node(state: MedicalState) -> dict:
    """Étape Human-in-the-Loop représentant le médecin traitant."""
    review = interrupt(
        {
            "type": "physician_review",
            "title": "Validation médecin",
            "patient_case": state.get("patient_case", ""),
            "diagnostic_summary": state.get("diagnostic_summary", ""),
            "interim_care": state.get("interim_care", ""),
            "instruction": "Le médecin doit ajouter un traitement ou une conduite à tenir avant le rapport final.",
        }
    )

    physician_treatment = _normalize_physician_review(review)
    if not physician_treatment:
        physician_treatment = "Le médecin recommande une surveillance et une consultation selon l'évolution."

    return {
        "physician_treatment": physician_treatment,
        "next": "report_agent",
    }
