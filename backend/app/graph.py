from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode

from app.state import MedicalState
from app.nodes.supervisor import supervisor_node, route_supervisor
from app.nodes.diagnostic_agent import diagnostic_agent_node, route_diagnostic_agent
from app.nodes.physician_review import physician_review_node
from app.nodes.report_agent import report_agent_node
from app.tools.patient_tools import ask_patient
from app.tools.care_tools import recommend_interim_care

workflow = StateGraph(MedicalState)

workflow.add_node("supervisor", supervisor_node)
workflow.add_node("diagnostic_agent", diagnostic_agent_node)
workflow.add_node("diagnostic_tools", ToolNode([ask_patient, recommend_interim_care]))
workflow.add_node("physician_review", physician_review_node)
workflow.add_node("report_agent", report_agent_node)

workflow.add_edge(START, "supervisor")

workflow.add_conditional_edges(
    "supervisor",
    route_supervisor,
    {
        "diagnostic_agent": "diagnostic_agent",
        "physician_review": "physician_review",
        "report_agent": "report_agent",
        "FINISH": END,
    },
)

workflow.add_conditional_edges(
    "diagnostic_agent",
    route_diagnostic_agent,
    {
        "diagnostic_tools": "diagnostic_tools",
        "supervisor": "supervisor",
    }
)
workflow.add_edge("diagnostic_tools", "diagnostic_agent")

workflow.add_edge("physician_review", "supervisor")
workflow.add_edge("report_agent", "supervisor")

memory = MemorySaver()
graph = workflow.compile(checkpointer=memory)
