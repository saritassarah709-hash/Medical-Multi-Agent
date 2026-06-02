import json
from langchain_core.tools import tool
from app.tools.mcp_client import get_clinical_guidelines


@tool
def recommend_interim_care(case_type: str, diagnostic_summary: str) -> str:
    """Génère une recommandation intermédiaire prudente via un outil MCP."""
    raw_guidelines = get_clinical_guidelines(case_type)

    try:
        guidelines = json.loads(raw_guidelines)
        orientation = guidelines.get("orientation", "Orientation générale prudente.")
        advice = guidelines.get("advice", [])
    except Exception:
        orientation = "Orientation générale prudente."
        advice = [raw_guidelines]

    advice_text = "\n".join([f"- {item}" for item in advice])

    return (
        f"Recommandation intermédiaire générale : {orientation}\n"
        f"Mesures proposées :\n{advice_text}\n\n"
        "Important : cette recommandation est préliminaire et ne remplace pas l'avis du médecin."
    )
