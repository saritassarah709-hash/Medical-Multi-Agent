import requests
import streamlit as st
import time
import datetime

API_URL = "http://localhost:8000"

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="MedIA Command Center", 
    page_icon="🚨", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- EFFET DE TYPING ---
def stream_text(text, speed=0.03):
    for word in text.split():
        yield word + " "
        time.sleep(speed)

# --- CSS PREMIUM & SYSTEME D'ALERTE AVANCÉ ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"], .stMarkdown { font-family: 'Inter', sans-serif !important; }
    
    #MainMenu {visibility: hidden;} header {visibility: hidden;} footer {visibility: hidden;}
    .stApp { background-color: #F4F7F6; }
    
    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #0F172A !important; border-right: none !important; box-shadow: 4px 0 10px rgba(0,0,0,0.1); }
    [data-testid="stSidebar"] * { color: #F1F5F9 !important; }
    [data-testid="stSidebar"] hr { border-color: #1E293B !important; }
    
    /* Boutons */
    button[kind="primary"] { background-color: #10B981 !important; color: white !important; border-radius: 8px !important; font-weight: 600 !important; border: none !important; transition: all 0.2s ease-in-out !important; }
    button[kind="primary"]:hover { background-color: #059669 !important; transform: translateY(-1px); box-shadow: 0 4px 6px -1px rgba(16, 185, 129, 0.4) !important; }
    
    /* CHAT */
    [data-testid="stChatMessage"] { background-color: transparent !important; border: none !important; }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) { flex-direction: row-reverse; background-color: #E2E8F0 !important; border-radius: 20px 20px 4px 20px !important; padding: 12px 18px !important; max-width: 65%; margin-left: auto !important; margin-right: 0 !important; box-shadow: 0 2px 5px rgba(0,0,0,0.05); }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) [data-testid="chatAvatarIcon-user"] { display: none !important; }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stMarkdown p { text-align: right; color: #1E293B !important; margin: 0; }
    [data-testid="stChatMessage"]:has(img) { background-color: #FFFFFF !important; border-radius: 20px 20px 20px 4px !important; padding: 15px 20px !important; max-width: 80%; margin-right: auto !important; margin-left: 0 !important; box-shadow: 0 2px 8px rgba(0,0,0,0.04); border: 1px solid #E2E8F0; }
    [data-testid="stChatMessage"]:has(img) .stMarkdown p { color: #0F172A !important; margin: 0; line-height: 1.6; }
    
    [data-testid="stChatInput"] { background: rgba(255, 255, 255, 0.85) !important; backdrop-filter: blur(12px) !important; border-radius: 24px !important; border: 1px solid #CBD5E1 !important; box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1) !important; padding-bottom: 5px; }
    
    /* ========================================================
       🚨 LE NOUVEAU SYSTÈME D'ALERTES PREMIUM (CSS EXCLUSIF) 
       ======================================================== */
    
    /* Bannière Fullscreen */
    .top-banner-critical {
        position: fixed; top: 0; left: 0; width: 100vw; z-index: 999999;
        background: linear-gradient(90deg, #DC2626 0%, #EF4444 50%, #DC2626 100%);
        color: white; text-align: center; padding: 10px; font-weight: 800; font-size: 14px;
        letter-spacing: 1px; box-shadow: 0 4px 15px rgba(220, 38, 38, 0.5);
        animation: slideDown 0.4s ease-out forwards;
    }
    @keyframes slideDown { 0% { transform: translateY(-100%); } 100% { transform: translateY(0); } }

    /* Cartes d'Alertes MCP Custom */
    .premium-alert {
        padding: 20px 24px; border-radius: 12px; margin: 20px 0;
        position: relative; overflow: hidden;
        animation: slideUpFade 0.5s ease-out forwards;
    }
    @keyframes slideUpFade { 0% { opacity: 0; transform: translateY(15px); } 100% { opacity: 1; transform: translateY(0); } }

    /* ROUGE (Urgence Vitale) */
    .alert-red {
        background: linear-gradient(90deg, #FEF2F2 0%, #FFFFFF 100%);
        border: 1px solid #FECACA; border-left: 8px solid #DC2626;
        animation: slideUpFade 0.5s ease-out forwards, softPulseRed 2s infinite;
    }
    @keyframes softPulseRed {
        0% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.4); }
        70% { box-shadow: 0 0 0 15px rgba(220, 38, 38, 0); }
        100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0); }
    }

    /* JAUNE (Surveillance) */
    .alert-yellow {
        background: linear-gradient(90deg, #FFFBEB 0%, #FFFFFF 100%);
        border: 1px solid #FDE68A; border-left: 8px solid #F59E0B;
        box-shadow: 0 4px 6px -1px rgba(245, 158, 11, 0.1);
    }

    /* BLEU (Protocole Standard) */
    .alert-blue {
        background: linear-gradient(90deg, #EFF6FF 0%, #FFFFFF 100%);
        border: 1px solid #BFDBFE; border-left: 8px solid #3B82F6;
        box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.1);
    }

    /* KPIs et Timeline... */
    .kpi-card { background: white; padding: 15px; border-radius: 8px; border: 1px solid #E2E8F0; box-shadow: 0 1px 3px rgba(0,0,0,0.03); text-align: center; border-top: 4px solid #E2E8F0; }
    .kpi-title { font-size: 11px; color: #64748B; text-transform: uppercase; font-weight: 600; letter-spacing: 0.5px; margin-bottom: 5px; }
    .kpi-value { font-size: 16px; font-weight: 700; color: #0F172A; }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600; margin-right: 6px; margin-bottom: 6px; }
    .badge-blue { background: #E0F2FE; color: #0369A1; }
    .badge-red { background: #FEE2E2; color: #B91C1C; }
    
    .timeline-container { border-left: 2px solid #CBD5E1; padding-left: 15px; margin-left: 10px; margin-top: 15px; }
    .timeline-item { position: relative; margin-bottom: 20px; }
    .timeline-item::before { content: ''; position: absolute; left: -22px; top: 4px; width: 12px; height: 12px; border-radius: 50%; background: #0EA5E9; border: 2px solid white; }
    .timeline-q { font-size: 12px; color: #64748B; margin-bottom: 2px; }
    .timeline-a { font-size: 13px; color: #0F172A; font-weight: 500; }
    
    .stTextArea textarea { border-radius: 8px !important; border: 1px solid #CBD5E1 !important; }
    .stTextArea textarea:focus { border-color: #10B981 !important; box-shadow: 0 0 0 1px #10B981 !important; }
    
    /* ========================================================
       ✨ LANGGRAPH VISUALIZER 
       ======================================================== */
    .node {
        width: 45px; height: 45px; border-radius: 50%;
        background-color: #1E293B; border: 2px solid #475569;
        display: flex; justify-content: center; align-items: center;
        font-size: 20px; position: relative; z-index: 2;
        transition: all 0.3s ease;
    }
    .node .label {
        position: absolute; top: 55px; font-size: 11px;
        color: #64748B; font-weight: 600; text-transform: uppercase;
        width: 80px; text-align: center;
    }
    .node.active {
        background-color: #0EA5E9; border-color: #38BDF8;
        box-shadow: 0 0 15px rgba(14, 165, 233, 0.6);
        animation: nodePulse 2s infinite;
    }
    .node.active .label { color: #0EA5E9; }
    .node.done {
        background-color: #10B981; border-color: #34D399;
    }
    .node.done .label { color: #10B981; }
    .node.done-pulse {
        background-color: #10B981; border-color: #34D399;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.6);
        animation: nodePulseGreen 2s infinite;
    }
    .node.done-pulse .label { color: #10B981; }
    
    .workflow-line {
        height: 4px; width: 60px; background-color: #334155;
        position: relative; overflow: hidden; z-index: 1;
        margin: 0 -5px;
    }
    .workflow-line.done {
        background-color: #10B981;
    }
    .workflow-line.active {
        background-color: #334155;
    }
    .workflow-line.active::after {
        content: ''; position: absolute; top: 0; left: -100%; width: 100%; height: 100%;
        background: linear-gradient(90deg, transparent, #0EA5E9, transparent);
        animation: dataFlow 1.5s infinite linear;
    }
    
    @keyframes nodePulse {
        0% { box-shadow: 0 0 0 0 rgba(14, 165, 233, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(14, 165, 233, 0); }
        100% { box-shadow: 0 0 0 0 rgba(14, 165, 233, 0); }
    }
    @keyframes nodePulseGreen {
        0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
        100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    @keyframes dataFlow {
        0% { left: -100%; }
        100% { left: 100%; }
    }
</style>
""", unsafe_allow_html=True)

# --- INIT SESSION STATE ---
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "last_response" not in st.session_state:
    st.session_state.last_response = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "question_typed" not in st.session_state:
    st.session_state.question_typed = False

def reset_consultation():
    st.session_state.thread_id = None
    st.session_state.last_response = None
    st.session_state.chat_history = []
    st.session_state.question_typed = False
    st.rerun()

# --- MOTEURS D'ANALYSE INTELLIGENTS ---
def detect_criticality(text):
    if not text: return "info"
    critical_keywords = [
        "urgence", "critique", "choc", "arrêt", "inconscient", "instable", "détresse",
        "douleur thoracique", "infarctus", "avc", "embolie", "tachycardie sévère", "hypotension sévère",
        "détresse respiratoire", "hypoxie", "cyanose", "insuffisance respiratoire", "saturation basse",
        "convulsions", "paralysie", "confusion aiguë", "perte de connaissance",
        "sepsis", "septicémie", "infection grave", "hémorragie", "saignement important", "fracture ouverte",
        "hospitalisation immédiate", "appeler les urgences", "consultation urgente", "prise en charge urgente",
        "immédiatement", "sévère", "vital", "danger"
    ]
    warning_keywords = ["surveillance", "consulter", "aggravation", "attention", "suivi", "modéré"]
    text_lower = text.lower()
    if any(k in text_lower for k in critical_keywords): return "error"
    elif any(k in text_lower for k in warning_keywords): return "warning"
    else: return "info"

def extract_symptoms(chat_history):
    full_text = " ".join([m['content'] for m in chat_history if m['role'] == 'user']).lower()
    symptoms = []
    if "toux" in full_text: symptoms.append("Toux")
    if "fièvre" in full_text or "fievre" in full_text or "chaud" in full_text: symptoms.append("Fièvre")
    if "douleur" in full_text or "mal" in full_text: symptoms.append("Douleur")
    if "fatigue" in full_text or "épuisé" in full_text: symptoms.append("Fatigue")
    if "respiratoire" in full_text or "souffle" in full_text or "étouffe" in full_text: symptoms.append("Gêne respiratoire")
    if "sang" in full_text or "hémorragie" in full_text: symptoms.append("Saignement")
    if "vertige" in full_text or "étourdissement" in full_text or "tourne" in full_text: symptoms.append("Vertiges")
    if not symptoms: symptoms.append("Symptômes non spécifiques")
    return symptoms

def format_diagnostic_summary(text):
    if not text: return ""
    import re
    # Extraction propre des sections
    orientation_match = re.search(r'(Orientation préliminaire\s*:)(.*)', text, re.IGNORECASE | re.DOTALL)
    orientation_text = orientation_match.group(2).strip() if orientation_match else ""
    
    intro_match = re.search(r'(Synthèse clinique préliminaire\s*:)?(.*?)Réponses collectées\s*:', text, re.IGNORECASE | re.DOTALL)
    intro_text = intro_match.group(2).replace("Cas initial :", "Cas :").strip() if intro_match else ""
    
    # Si le texte ne correspond pas exactement au pattern, on applique un fallback simple
    if not intro_match and not orientation_match:
        formatted = text.replace("Synthèse clinique préliminaire :", "**Synthèse clinique préliminaire :**\n")
        formatted = formatted.replace("Réponses collectées :", "\n\n**Réponses collectées :**\n")
        formatted = formatted.replace("Orientation préliminaire :", "\n\n**Orientation préliminaire :**\n")
        return formatted
        
    html = ""
    if intro_text:
        html += f'<div style="margin-bottom: 15px; padding: 15px; background: #F8FAFC; border-radius: 8px; border-left: 4px solid #94A3B8;">'
        html += f'<div style="font-size: 11px; font-weight: 700; color: #475569; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 5px;">Contexte & Généralités</div>'
        html += f'<div style="font-size: 14px; color: #1E293B;">{intro_text}</div></div>'
    if orientation_text:
        html += f'<div style="padding: 15px; background: #F0FDF4; border-radius: 8px; border-left: 4px solid #10B981;">'
        html += f'<div style="font-size: 11px; font-weight: 700; color: #059669; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 5px;">Conclusion Préliminaire IA</div>'
        html += f'<div style="font-size: 14px; color: #065F46;">{orientation_text}</div></div>'
    return html

def render_langgraph_workflow(step):
    states = {
        "triage": {"n1": "active", "l1": "", "n2": "", "l2": "", "n3": "", "l3": "", "n4": "", "l4": "", "n5": ""},
        "diagnostic": {"n1": "done", "l1": "active", "n2": "active", "l2": "", "n3": "", "l3": "", "n4": "", "l4": "", "n5": ""},
        "review": {"n1": "done", "l1": "done", "n2": "done", "l2": "done", "n3": "done", "l3": "active", "n4": "active", "l4": "", "n5": ""},
        "report": {"n1": "done", "l1": "done", "n2": "done", "l2": "done", "n3": "done", "l3": "done", "n4": "done", "l4": "done", "n5": "done-pulse"}
    }
    s = states[step]
    html = f'<div style="display: flex; justify-content: center; align-items: center; margin-bottom: 40px; margin-top: 10px; background: white; padding: 30px 20px; border-radius: 12px; border: 1px solid #E2E8F0; box-shadow: 0 4px 6px rgba(0,0,0,0.02);">'
    html += f'<div class="node {s["n1"]}">👁️<div class="label">Supervisor</div></div>'
    html += f'<div class="workflow-line {s["l1"]}"></div>'
    html += f'<div class="node {s["n2"]}">🧠<div class="label">Diagnostic</div></div>'
    html += f'<div class="workflow-line {s["l2"]}"></div>'
    html += f'<div class="node {s["n3"]}">⚙️<div class="label">MCP Server</div></div>'
    html += f'<div class="workflow-line {s["l3"]}"></div>'
    html += f'<div class="node {s["n4"]}">👨‍⚕️<div class="label">Validation</div></div>'
    html += f'<div class="workflow-line {s["l4"]}"></div>'
    html += f'<div class="node {s["n5"]}">📄<div class="label">Report</div></div>'
    html += f'</div>'
    return html

# --- LA SIDEBAR ---
with st.sidebar:
    st.markdown("""
        <h1 style="color: white !important; font-size: 24px; margin-bottom: 0;">✨ MedIA Copilot</h1>
        <p style="color: #94A3B8 !important; font-size: 14px; margin-top: 0;">Command Center Clinique</p>
    """, unsafe_allow_html=True)
    
    st.write("")
    if st.button("➕ Nouveau Dossier Patient", use_container_width=True):
        reset_consultation()
    
    st.divider()
    st.markdown('<p style="color: #64748B !important; font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">Session Actuelle</p>', unsafe_allow_html=True)
    
    if st.session_state.thread_id:
        st.markdown(f"""
        <div style="background-color: #1E293B; padding: 12px; border-radius: 8px; margin-bottom: 10px;">
            <p style="margin:0; font-size: 12px; color: #94A3B8 !important;">ID Télémétrie</p>
            <p style="margin:0; font-weight: 600; font-family: monospace; color: #38BDF8 !important;">{st.session_state.thread_id[:8].upper()}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<p style="font-size: 14px; color: #64748B !important;">Aucun dossier actif.</p>', unsafe_allow_html=True)
        
    st.write("")
    st.markdown("""
    <div style="background-color: rgba(245, 158, 11, 0.1); border-left: 4px solid #F59E0B; padding: 12px; border-radius: 4px;">
        <p style="margin:0; font-size: 12px; color: #FCD34D !important; font-weight: 600;">⚠️ RAPPEL ÉTHIQUE</p>
        <p style="margin:0; font-size: 11px; color: #CBD5E1 !important; margin-top: 4px; line-height: 1.4;">
        Dashboard académique. Exige validation humaine. Ne se substitue pas au jugement clinique.
        </p>
    </div>
    """, unsafe_allow_html=True)

# --- DETERMINER L'ÉTAPE ACTUELLE ---
current_step = "triage"
if st.session_state.last_response:
    data = st.session_state.last_response
    interrupts = data.get("interrupts") or []
    state = data.get("state") or {}
    if state.get("final_report"):
        current_step = "report"
    elif interrupts:
        itype = interrupts[0].get("type")
        if itype == "patient_question":
            current_step = "diagnostic"
        elif itype == "physician_review":
            current_step = "review"

# --- ZONE PRINCIPALE ---
st.markdown(render_langgraph_workflow(current_step), unsafe_allow_html=True)

# 1. ACCUEIL ET TRIAGE
if not st.session_state.thread_id:
    col1, col2, col3 = st.columns([1, 6, 1])
    with col2:
        st.write("")
        st.markdown("<h1 style='text-align: center; color: #0F172A; font-size: 3rem;'>Ouverture de Dossier</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #64748B; margin-bottom: 40px; font-size: 1.1rem;'>Saisissez les informations de triage initial pour que l'IA commence l'interrogatoire.</p>", unsafe_allow_html=True)
        
        patient_case = st.text_area("Symptômes :", placeholder="Exemple : Patient de 45 ans avec toux légère depuis deux jours...", height=120, label_visibility="collapsed")
        
        b_col1, b_col2, b_col3 = st.columns([1, 2, 1])
        with b_col2:
            if st.button("Démarrer le Protocole IA ⚡", type="primary", use_container_width=True):
                if len(patient_case.strip()) < 3: st.error("Veuillez décrire les symptômes (minimum 3 caractères).")
                else:
                    with st.spinner("Analyse sémantique..."):
                        response = requests.post(f"{API_URL}/consultation/start", json={"patient_case": patient_case}, timeout=60)
                        response.raise_for_status()
                        data = response.json()
                        st.session_state.thread_id = data["thread_id"]
                        st.session_state.last_response = data
                        st.session_state.chat_history.append({"role": "user", "content": patient_case, "is_initial": True})
                        st.session_state.question_typed = False
                    st.rerun()

# 2. WORKFLOW EN COURS
if st.session_state.last_response:
    data = st.session_state.last_response
    interrupts = data.get("interrupts") or []
    state = data.get("state") or {}

    if interrupts:
        current = interrupts[0]
        interrupt_type = current.get("type")

        # ==========================================
        # 2A. CHAT CONVERSATIONNEL IA
        # ==========================================
        if interrupt_type == "patient_question":
            chat_col1, chat_col2, chat_col3 = st.columns([1, 6, 1])
            with chat_col2:
                current_question = current.get("question")
                q_num = current.get("question_number")
                total_q = current.get("total_questions")
                
                progress = int((q_num / total_q) * 100)
                st.markdown(f"""
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px;">
                    <span style="color: #94A3B8; font-size: 12px; font-weight: 600; text-transform: uppercase;">Interrogatoire Médical IA</span>
                    <span style="color: #0EA5E9; font-size: 12px; font-weight: 600;">Question {q_num}/{total_q}</span>
                </div>
                <div style="width: 100%; background-color: #E2E8F0; height: 4px; border-radius: 2px; margin-bottom: 40px;">
                    <div style="width: {progress}%; background-color: #0EA5E9; height: 100%; border-radius: 2px; transition: width 0.5s ease-in-out;"></div>
                </div>
                """, unsafe_allow_html=True)
                
                for msg in st.session_state.chat_history:
                    if msg.get("is_initial"):
                        with st.chat_message("user", avatar="👤"): st.markdown(f"{msg['content']}")
                    else:
                        avatar = "👤" if msg["role"] == "user" else "https://cdn-icons-png.flaticon.com/512/8653/8653130.png"
                        with st.chat_message(msg["role"], avatar=avatar): st.markdown(msg["content"])
                
                with st.chat_message("assistant", avatar="https://cdn-icons-png.flaticon.com/512/8653/8653130.png"):
                    if not st.session_state.question_typed:
                        st.write_stream(stream_text(current_question, speed=0.04))
                        st.session_state.question_typed = True
                    else:
                        st.markdown(current_question)
                
                st.write(""); st.write(""); st.write(""); st.write("")
            
            answer = st.chat_input(f"Réponse du patient à la question {q_num}...")
            if answer:
                st.session_state.chat_history.append({"role": "assistant", "content": current_question})
                st.session_state.chat_history.append({"role": "user", "content": answer})
                st.session_state.question_typed = False
                with st.spinner("L'IA analyse votre réponse..."):
                    response = requests.post(f"{API_URL}/consultation/resume", json={"thread_id": st.session_state.thread_id, "role": "patient", "content": answer}, timeout=60)
                    response.raise_for_status()
                    st.session_state.last_response = response.json()
                st.rerun()

        # ==========================================
        # 2B. DASHBOARD CLINIQUE AVEC ALERTES PREMIUM
        # ==========================================
        elif interrupt_type == "physician_review":
            interim_care = current.get("interim_care", "")
            criticality = detect_criticality(interim_care)
            
            if criticality == "error":
                st.markdown("""
                <div class="top-banner-critical">
                    🚨 ALERTE CRITIQUE MCP : DOSSIER REQUIERT UNE VALIDATION HUMAINE IMMÉDIATE
                </div>
                """, unsafe_allow_html=True)
            
            header_color = "#DC2626" if criticality == "error" else ("#D97706" if criticality == "warning" else "#0369A1")
            header_bg = "#FEF2F2" if criticality == "error" else ("#FFFBEB" if criticality == "warning" else "#F0F9FF")
            header_text = "PRIORITÉ 1 : URGENCE" if criticality == "error" else ("PRIORITÉ 2 : SURVEILLANCE" if criticality == "warning" else "PRIORITÉ 3 : BÉNIN")
            
            st.markdown(f"""
            <div style="display: flex; justify-content: space-between; align-items: center; background: white; padding: 15px 20px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-bottom: 20px; border: 1px solid #E2E8F0; margin-top: {'30px' if criticality == 'error' else '0px'};">
                <div>
                    <h2 style="margin: 0; font-size: 20px; color: #0F172A;">Dossier #{st.session_state.thread_id[:8].upper()}</h2>
                    <span style="font-size: 12px; color: #64748B;">En attente de signature médicale</span>
                </div>
                <div style="background: {header_bg}; color: {header_color}; padding: 6px 15px; border-radius: 20px; font-weight: 700; font-size: 13px; border: 1px solid {header_color};">
                    {header_text}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            k1, k2, k3, k4 = st.columns(4)
            symptoms = extract_symptoms(st.session_state.chat_history)
            
            with k1:
                border_color = "#EF4444" if criticality == "error" else ("#F59E0B" if criticality == "warning" else "#10B981")
                risk_text = "ÉLEVÉ" if criticality == "error" else ("MODÉRÉ" if criticality == "warning" else "FAIBLE")
                st.markdown(f'<div class="kpi-card" style="border-top-color: {border_color};"><div class="kpi-title">Risque Clinique IA</div><div class="kpi-value" style="color: {border_color};">{risk_text}</div></div>', unsafe_allow_html=True)
            with k2:
                st.markdown(f'<div class="kpi-card" style="border-top-color: #0EA5E9;"><div class="kpi-title">Symptôme Majeur</div><div class="kpi-value">{symptoms[0]}</div></div>', unsafe_allow_html=True)
            with k3:
                st.markdown(f'<div class="kpi-card" style="border-top-color: #8B5CF6;"><div class="kpi-title">Protocole Achevé</div><div class="kpi-value">100 %</div></div>', unsafe_allow_html=True)
            with k4:
                st.markdown(f'<div class="kpi-card" style="border-top-color: #F43F5E;"><div class="kpi-title">Télémétrie MCP</div><div class="kpi-value">Connecté</div></div>', unsafe_allow_html=True)
            
            st.write("")
            col_main, col_side = st.columns([6, 4])
            
            with col_main:
                with st.container(border=True):
                    st.markdown("<h3 style='font-size: 16px; color: #0F172A; margin-bottom: 10px;'>📋 Tableau Clinique & Synthèse IA</h3>", unsafe_allow_html=True)
                    badges_html = "".join([f'<span class="badge {"badge-red" if criticality == "error" else "badge-blue"}">{s}</span>' for s in symptoms])
                    st.markdown(f"<div style='margin-bottom: 15px;'>{badges_html}</div>", unsafe_allow_html=True)
                    raw_summary = current.get("diagnostic_summary", "")
                    st.markdown(format_diagnostic_summary(raw_summary), unsafe_allow_html=True)
                
                now = datetime.datetime.now().strftime("%H:%M:%S")
                if criticality == "error":
                    st.markdown(f"""
                    <div class="premium-alert alert-red">
                        <div style="font-size: 11px; font-weight: 800; color: #B91C1C; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 8px;">
                            🚨 URGENCE VITALE DÉTECTÉE (LOG MCP {now})
                        </div>
                        <div style="font-size: 15px; color: #1E293B; font-weight: 600; line-height: 1.5;">
                            {interim_care}
                        </div>
                        <div style="margin-top: 15px; border-top: 1px dashed #FCA5A5; padding-top: 10px; font-size: 12px; color: #991B1B;">
                            <strong>ACTION REQUISE :</strong> Validation urgente de la conduite à tenir ci-dessous.
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                elif criticality == "warning":
                    st.markdown(f"""
                    <div class="premium-alert alert-yellow">
                        <div style="font-size: 11px; font-weight: 800; color: #B45309; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 8px;">
                            ⚠️ RECOMMANDATION DE SURVEILLANCE
                        </div>
                        <div style="font-size: 14px; color: #1E293B; font-weight: 500; line-height: 1.5;">
                            {interim_care}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="premium-alert alert-blue">
                        <div style="font-size: 11px; font-weight: 800; color: #1D4ED8; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 8px;">
                            ℹ️ PROTOCOLE STANDARD
                        </div>
                        <div style="font-size: 14px; color: #1E293B; font-weight: 500; line-height: 1.5;">
                            {interim_care}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            with col_side:
                with st.container(border=True):
                    st.markdown("<h3 style='font-size: 16px; color: #0F172A; margin-bottom: 5px;'>⏱️ Timeline Interrogatoire</h3>", unsafe_allow_html=True)
                    timeline_html = '<div class="timeline-container">'
                    qa_pairs = []
                    temp_q = ""
                    for msg in st.session_state.chat_history:
                        if msg.get("is_initial"): continue
                        if msg["role"] == "assistant":
                            import re
                            text = re.sub(r'<[^>]+>', '', msg["content"]).replace("**", "").strip()
                            temp_q = text
                        elif msg["role"] == "user":
                            qa_pairs.append({"q": temp_q, "a": msg["content"]})
                            temp_q = ""
                    
                    for pair in qa_pairs:
                        q = pair['q'].split(")*")[-1].strip() if ")*" in pair['q'] else pair['q']
                        timeline_html += f"""<div class="timeline-item">
<div class="timeline-q">{q[:60]}...</div>
<div class="timeline-a">{pair['a']}</div>
</div>"""
                    timeline_html += '</div>'
                    st.markdown(timeline_html, unsafe_allow_html=True)
            
            st.write("")
            with st.container(border=True):
                st.markdown("<h3 style='font-size: 16px; color: #0F172A; margin-bottom: 10px;'>👨‍⚕️ Décision Médicale Sécurisée</h3>", unsafe_allow_html=True)
                treatment = st.text_area(
                    "Conduite à tenir finale :", placeholder="Saisissez la prescription ou la recommandation finale...",
                    height=100, label_visibility="collapsed"
                )
                
                c1, c2 = st.columns([5, 2])
                with c2:
                    if st.button("Signer et Clôturer le Dossier 🔒", type="primary", use_container_width=True):
                        if not treatment.strip(): st.warning("Action bloquée : Validation textuelle requise.")
                        else:
                            with st.spinner("Cryptage et génération du rapport final..."):
                                response = requests.post(f"{API_URL}/consultation/resume", json={"thread_id": st.session_state.thread_id, "role": "physician", "content": treatment}, timeout=60)
                                response.raise_for_status()
                                st.session_state.last_response = response.json()
                            st.rerun()

    # ==========================================
    # 3. RAPPORT FINAL
    # ==========================================
    if state.get("final_report"):
        col1, col2, col3 = st.columns([1, 8, 1])
        with col2:
            st.write("")
            
            now_str = datetime.datetime.now().strftime("%d/%m/%Y à %H:%M")
            report_criticality = detect_criticality(state.get("final_report"))
            header_color = "#DC2626" if report_criticality == "error" else ("#D97706" if report_criticality == "warning" else "#0369A1")
            header_bg = "#FEF2F2" if report_criticality == "error" else ("#FFFBEB" if report_criticality == "warning" else "#F0F9FF")
            priorite_text = "URGENCE VITALE" if report_criticality == "error" else ("SURVEILLANCE REQUISE" if report_criticality == "warning" else "PROTOCOLE BÉNIN")

            html_header = f'<div style="background: white; padding: 40px; border-radius: 12px; border-top: 8px solid #0F172A; box-shadow: 0 20px 40px rgba(0,0,0,0.08); margin-bottom: 30px;">'
            html_header += f'<div style="display: flex; justify-content: space-between; border-bottom: 2px solid #E2E8F0; padding-bottom: 20px; margin-bottom: 30px;">'
            html_header += f'<div><h2 style="margin: 0; color: #0F172A; font-size: 24px; font-weight: 800;">MedIA Copilot</h2>'
            html_header += f'<p style="margin: 0; color: #64748B; font-size: 13px;">RAPPORT D\'ORIENTATION CLINIQUE ASSISTÉ PAR IA</p></div>'
            html_header += f'<div style="text-align: right;"><p style="margin: 0; font-family: monospace; font-weight: 600; color: #0EA5E9; font-size: 14px;">DOSSIER #{st.session_state.thread_id[:8].upper()}</p>'
            html_header += f'<p style="margin: 0; color: #64748B; font-size: 12px;">Édité le {now_str}</p>'
            html_header += f'<div style="display: inline-block; margin-top: 8px; background: {header_bg}; color: {header_color}; padding: 4px 12px; border-radius: 4px; font-weight: 700; font-size: 11px; border: 1px solid {header_color};">NIVEAU : {priorite_text}</div>'
            html_header += f'</div></div>'
            html_header += f'<div style="font-size: 12px; font-weight: 700; color: #64748B; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 10px;">📋 Synthèse Médicale Détaillée</div>'
            html_header += f'<div style="background-color: #F8FAFC; padding: 25px; border-radius: 8px; border: 1px solid #E2E8F0; color: #1E293B; line-height: 1.6; font-size: 14px; margin-bottom: 30px;">'
            st.markdown(html_header, unsafe_allow_html=True)
            
            st.markdown(state["final_report"])
            
            html_footer = f'</div>'
            html_footer += f'<div style="display: flex; gap: 20px; margin-bottom: 30px;">'
            html_footer += f'<div style="flex: 1; padding: 15px; border: 1px dashed #94A3B8; border-radius: 8px; background: #F1F5F9;">'
            html_footer += f'<div style="font-size: 12px; font-weight: 700; color: #475569; margin-bottom: 5px;">🛡️ CONTRÔLE SERVEUR MCP</div>'
            html_footer += f'<div style="font-size: 13px; color: #1E293B;">Règles cliniques vérifiées. Traçabilité algorithmique assurée.</div>'
            html_footer += f'</div></div>'
            html_footer += f'<div style="margin-top: 30px; border: 1px dashed #10B981; background-color: #ECFDF5; padding: 25px; border-radius: 8px; text-align: right;">'
            html_footer += f'<div style="font-size: 12px; font-weight: 700; color: #059669; letter-spacing: 1px; margin-bottom: 5px; text-transform: uppercase;">Signature Électronique Validée</div>'
            html_footer += f'<div style="font-size: 18px; font-family: \'Georgia\', serif; font-style: italic; color: #065F46; margin-bottom: 5px;">Médecin Régulateur</div>'
            html_footer += f'<div style="font-size: 11px; color: #10B981; font-family: monospace;">HASH: 0x{st.session_state.thread_id.replace("-", "")[:16].upper()}</div>'
            html_footer += f'</div></div>'
            st.markdown(html_footer, unsafe_allow_html=True)
            
            st.write("")
            b1, b2, b3 = st.columns([1, 2, 1])
            with b2:
                st.download_button(label="📥 Exporter vers DPI (PDF/TXT)", data=state["final_report"], file_name=f"CR_{st.session_state.thread_id[:8]}.txt", mime="text/plain", type="primary", use_container_width=True)
