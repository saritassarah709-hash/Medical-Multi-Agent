from typing import Annotated, Literal
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class MedicalState(TypedDict, total=False):
    """État partagé entre les agents LangGraph.

    Le projet est académique : il produit une orientation clinique préliminaire,
    jamais un diagnostic médical définitif.
    """

    messages: Annotated[list, add_messages]
    next: Literal["diagnostic_agent", "physician_review", "report_agent", "FINISH"]

    thread_id: str
    patient_case: str

    questions: list[str]
    patient_answers: list[str]
    question_count: int

    case_type: str
    diagnostic_summary: str
    interim_care: str
    physician_treatment: str
    final_report: str
