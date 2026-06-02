from app.state import MedicalState


def supervisor_node(state: MedicalState) -> dict:
    """Orchestre le workflow et choisit la prochaine étape."""
    if state.get("final_report"):
        return {"next": "FINISH"}

    if not state.get("diagnostic_summary"):
        return {"next": "diagnostic_agent"}

    if not state.get("physician_treatment"):
        return {"next": "physician_review"}

    return {"next": "report_agent"}


def route_supervisor(state: MedicalState) -> str:
    """Fonction utilisée par add_conditional_edges."""
    return state.get("next", "diagnostic_agent")
