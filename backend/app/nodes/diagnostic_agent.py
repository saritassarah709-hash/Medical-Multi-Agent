from dotenv import load_dotenv
load_dotenv()

import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from app.state import MedicalState
from app.tools.patient_tools import ask_patient
from app.tools.care_tools import recommend_interim_care

# Configuration pour utiliser l'API gratuite Hugging Face (compatible OpenAI)
# Assurez-vous que HUGGINGFACEHUB_API_TOKEN est dans votre fichier .env
llm = ChatOpenAI(
    model="meta-llama/Meta-Llama-3-70B-Instruct",
    api_key=os.getenv("HUGGINGFACEHUB_API_TOKEN", "hf_xxxx"),
    base_url="https://api-inference.huggingface.co/v1/",
    temperature=0.2
)

tools = [ask_patient, recommend_interim_care]
# On force le LLM à appeler un outil à chaque fois pour éviter les boucles infinies
llm_with_tools = llm.bind_tools(tools, tool_choice="any")

SYSTEM_PROMPT = """Tu es un agent médical de pré-diagnostic.
Ton rôle est d'analyser le cas d'un patient et de lui poser EXACTEMENT 5 questions pour clarifier sa situation.
Règles :
1. Pose les questions UNE PAR UNE (utilise l'outil ask_patient pour poser chaque question, avec question_number de 1 à 5).
2. La question doit être dynamique et dépendre des réponses précédentes du patient, mais tu dois t'assurer de couvrir les symptômes, la durée, la gravité, les antécédents, et les signaux d'alerte.
3. Une fois que tu as posé les 5 questions et reçu les 5 réponses, tu DOIS analyser le cas et appeler l'outil `recommend_interim_care` en fournissant :
   - case_type: "red_flags" (si urgence/gravité/douleur thoracique/etc), "respiratory" (si symptômes respiratoires simples), ou "general" (sinon).
   - diagnostic_summary: Une synthèse clinique préliminaire détaillée en te basant sur le cas initial et les 5 réponses.

Rappel: Ce système est académique et ne remplace pas une consultation médicale.
"""

def diagnostic_agent_node(state: MedicalState) -> dict:
    """Agent LLM qui pose 5 questions et génère une recommandation."""
    messages = state.get("messages", [])
    
    # Si le dernier message est le retour de l'outil recommend_interim_care, on a fini le diagnostic.
    # On extrait la recommandation et on sort sans invoquer le LLM pour éviter une boucle.
    if messages and isinstance(messages[-1], ToolMessage) and getattr(messages[-1], "name", "") == "recommend_interim_care":
        return {"interim_care": messages[-1].content}
        
    # Initialisation de la conversation
    if not messages or not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        
    if not any(isinstance(m, HumanMessage) and "Cas patient initial :" in str(m.content) for m in messages):
        if state.get("patient_case"):
            messages.append(HumanMessage(content=f"Cas patient initial : {state['patient_case']}"))

    response = llm_with_tools.invoke(messages)
    
    updates = {"messages": [response]}
    
    # Extraire les variables d'état depuis les appels d'outils
    if hasattr(response, "tool_calls") and response.tool_calls:
        for tool_call in response.tool_calls:
            if tool_call["name"] == "recommend_interim_care":
                args = tool_call["args"]
                updates["case_type"] = args.get("case_type", "general")
                updates["diagnostic_summary"] = args.get("diagnostic_summary", "Synthèse non générée.")

    return updates

def route_diagnostic_agent(state: MedicalState) -> str:
    """Routeur pour l'agent de diagnostic."""
    messages = state.get("messages", [])
    if messages and hasattr(messages[-1], "tool_calls") and messages[-1].tool_calls:
        return "diagnostic_tools"
    return "supervisor"
