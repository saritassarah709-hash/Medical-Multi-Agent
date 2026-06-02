from langchain_core.tools import tool
from langgraph.types import interrupt


@tool
def ask_patient(question: str, question_number: int) -> dict:
    """Pose une question au patient et attend sa réponse via interrupt LangGraph."""
    response = interrupt(
        {
            "type": "patient_question",
            "title": "Question patient",
            "question_number": question_number,
            "total_questions": 5,
            "question": question,
            "instruction": "Répondez à la question pour continuer la consultation.",
        }
    )
    
    if isinstance(response, dict):
        return str(
            response.get("answer")
            or response.get("content")
            or response.get("text")
            or ""
        ).strip()
    return str(response).strip()
