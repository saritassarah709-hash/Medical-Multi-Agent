from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langgraph.types import Command

from app.graph import graph
from app.models import (
    SessionStartResponse,
    ConsultationStartRequest,
    ConsultationResumeRequest,
)

app = FastAPI(
    title="Système multi-agents médical académique",
    description="Workflow LangGraph avec Diagnostic Agent, Physician Review et Report Agent.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def _interrupts_to_json(result) -> list:
    raw_interrupts = []
    if isinstance(result, dict):
        raw_interrupts = result.get("__interrupt__", []) or []

    serialized = []
    for item in raw_interrupts:
        value = getattr(item, "value", item)
        serialized.append(value)
    return serialized


def _current_state(thread_id: str) -> dict:
    snapshot = graph.get_state(_config(thread_id))
    return dict(snapshot.values or {})


def _format_response(thread_id: str, result) -> dict:
    state = _current_state(thread_id)
    interrupts = _interrupts_to_json(result)
    status = "waiting" if interrupts else "completed" if state.get("final_report") else "running"
    return {
        "thread_id": thread_id,
        "status": status,
        "interrupts": interrupts,
        "state": state,
    }


@app.post("/sessions/start", response_model=SessionStartResponse)
def start_session():
    """Crée un identifiant de session/thread."""
    return SessionStartResponse(thread_id=str(uuid4()))


@app.post("/consultation/start")
def start_consultation(payload: ConsultationStartRequest):
    """Démarre une consultation et retourne la première interruption patient."""
    thread_id = payload.thread_id or str(uuid4())
    initial_state = {
        "thread_id": thread_id,
        "patient_case": payload.patient_case,
        "questions": [],
        "patient_answers": [],
        "question_count": 0,
    }
    result = graph.invoke(initial_state, config=_config(thread_id))
    return _format_response(thread_id, result)


@app.post("/consultation/resume")
def resume_consultation(payload: ConsultationResumeRequest):
    """Reprend le graphe après une réponse patient ou une validation médecin."""
    role = payload.role.lower().strip()

    if role not in {"patient", "physician", "medecin", "médecin"}:
        raise HTTPException(status_code=400, detail="role doit être patient ou physician")

    if role == "patient":
        resume_value = {"answer": payload.content, "role": "patient"}
    else:
        resume_value = {"treatment": payload.content, "role": "physician"}

    result = graph.invoke(Command(resume=resume_value), config=_config(payload.thread_id))
    return _format_response(payload.thread_id, result)


@app.get("/consultation/{thread_id}")
def get_consultation(thread_id: str):
    """Retourne l'état courant de la consultation."""
    try:
        state = _current_state(thread_id)
    except Exception as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {"thread_id": thread_id, "state": state}


@app.get("/consultation/{thread_id}/report")
def get_report(thread_id: str):
    """Retourne le rapport final si disponible."""
    state = _current_state(thread_id)
    report = state.get("final_report")
    if not report:
        raise HTTPException(status_code=404, detail="Rapport final pas encore généré")
    return {"thread_id": thread_id, "final_report": report}
