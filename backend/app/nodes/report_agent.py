from dotenv import load_dotenv
load_dotenv()

import os
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.state import MedicalState

# Configuration pour utiliser l'API gratuite Hugging Face (compatible OpenAI)
llm = ChatOpenAI(
    model="meta-llama/Meta-Llama-3-70B-Instruct",
    api_key=os.getenv("HUGGINGFACEHUB_API_TOKEN", "hf_xxxx"),
    base_url="https://api-inference.huggingface.co/v1/",
    temperature=0.2
)

DISCLAIMER = "Ce système ne remplace pas une consultation médicale."

SYSTEM_PROMPT = """Tu es un expert médical chargé de rédiger le rapport final d'orientation clinique.
Tu vas recevoir un récapitulatif des informations du dossier patient (cas initial, synthèse préliminaire, recommandation intermédiaire, validation du médecin).
Ton rôle est de formater ces informations sous forme d'un rapport structuré en Markdown, clair et professionnel.
Respecte les règles suivantes :
1. Ajoute un titre clair (par exemple : RAPPORT FINAL D'ORIENTATION CLINIQUE).
2. Ne modifie pas le fond médical ni l'avis du médecin, mets-les simplement en valeur avec un bon formatage (gras, listes à puces, etc.).
3. Assure-toi d'inclure les différentes sections de manière lisible.
4. N'invente pas d'informations supplémentaires.
"""

def report_agent_node(state: MedicalState) -> dict:
    """Génère le rapport final structuré via un LLM."""
    
    # Extraire les questions/réponses de l'historique si disponibles
    qa_text = "Historique conversationnel disponible dans le dossier."
    
    context = f"""
Voici les données à inclure dans le rapport :
Date de génération : {datetime.now().strftime('%d/%m/%Y %H:%M')}
Cas initial patient : {state.get('patient_case', 'Non renseigné')}
Type de cas identifié : {state.get('case_type', 'Général')}
Synthèse clinique préliminaire : {state.get('diagnostic_summary', 'Non renseigné')}
Recommandation intermédiaire : {state.get('interim_care', 'Non renseigné')}
Validation et décision finale du médecin traitant : {state.get('physician_treatment', 'Non renseigné')}

Rédige le rapport final structuré.
"""
    
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=context)
    ]
    
    response = llm.invoke(messages)
    final_report = response.content
    
    if DISCLAIMER not in final_report:
        final_report += f"\n\n**Avertissement éthique :** {DISCLAIMER}"

    return {
        "final_report": final_report,
        "next": "FINISH",
    }
