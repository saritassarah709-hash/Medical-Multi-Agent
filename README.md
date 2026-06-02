# ⚕️ Système Multi-Agents d'Orientation Clinique (LangGraph)

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red.svg)](https://streamlit.io/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-orange.svg)](https://python.langchain.com/docs/langgraph)

Projet académique (PFE) simulant un workflow d'orientation clinique préliminaire à l'aide de plusieurs agents intelligents collaboratifs, avec maintien d'une boucle de contrôle humain.

> ⚠️ **Avertissement Éthique** : Ce système est une stricte démonstration académique. Il ne remplace en aucun cas une consultation médicale réelle et ne fournit pas de diagnostic définitif. L'étape de validation par un médecin humain est structurellement obligatoire dans le workflow.

---

## 🌟 Fonctionnalités Clés

- **Intelligence Multi-Agents (LangGraph)** : Orchestration de plusieurs agents spécialisés (Superviseur, Diagnostic, Rapporteur).
- **Entretien Clinique Conversationnel** : L'IA pose dynamiquement 5 questions ciblées au patient via une interface de chat fluide avec historique persistant.
- **Human-in-the-Loop (HitL)** : Pause du graphe intelligent pour exiger une révision et validation par un médecin humain.
- **Système d'Alerte Intelligent (MCP)** : Détection dynamique de mots-clés de criticité (urgences vitales, neuro, cardio...) basée sur des guidelines externes injectées via le *Model Context Protocol* (MCP).
- **Dashboard Médical Professionnel** : Interface Streamlit moderne avec alertes visuelles (rouge = urgence, jaune = surveillance, bleu = bénin) et rapport de sortie formaté.

---

## 🏗️ Architecture du Système

L'application est divisée en 4 composants majeurs :

1. **Backend (LangGraph)** : Moteur d'état partagé (`MedicalState`) et graphe d'exécution multi-agents.
2. **API (FastAPI)** : Pont de communication exposant les routes HTTP de la consultation et gérant la persistance (`thread_id`).
3. **Serveur MCP (Model Context Protocol)** : Serveur local autonome stockant les règles cliniques (`clinical_rules.json`).
4. **Frontend (Streamlit)** : Interface utilisateur divisée en 4 écrans (Saisie patient, Chat interactif, Dashboard de revue médicale, Rapport généré).

### Les Agents LangGraph

* **Supervisor** : Chef d'orchestre routant les tâches vers le bon agent selon l'état actuel (`MedicalState`).
* **Diagnostic Agent** : Agent investigateur. Il analyse le cas, pose les questions interactives, génère une pré-synthèse et appelle le serveur MCP (via l'outil intégré) pour obtenir une première recommandation.
* **Physician Review (Humain)** : Nœud d'interruption. Met l'IA en pause et attend l'avis et la conduite à tenir finale saisis par le médecin via le dashboard.
* **Report Agent** : Secrétaire médical. Il compile tout l'historique et génère le compte-rendu final structuré (Markdown).

---

## 🚀 Installation

### 1. Prérequis
- Python 3.10+
- Un environnement virtuel

### 2. Cloner et Installer
```bash
cd medical_multiagents_langgraph

# Création et activation de l'environnement virtuel
python -m venv .venv
# Sur Windows :
.venv\Scripts\activate
# Sur macOS/Linux :
source .venv/bin/activate

# Installation des dépendances
pip install -r backend/requirements.txt
```

---

## 💻 Exécution de l'application

Le projet nécessite de lancer l'API et le Frontend en parallèle dans deux terminaux séparés.

### Étape 1 : Lancer l'API FastAPI (Backend)
Depuis la racine du projet :
```bash
uvicorn app.api:app --reload --app-dir backend
```
L'API tourne sur : `http://localhost:8000` (Documentation Swagger : `http://localhost:8000/docs`)

### Étape 2 : Lancer le Dashboard Streamlit (Frontend)
Dans un nouveau terminal (toujours avec l'environnement virtuel activé) :
```bash
streamlit run frontend/streamlit_app.py
```
L'interface est accessible sur : `http://localhost:8501`

*(Note : Le projet peut également être testé en console via `backend/test_graph_cli.py` ou visuellement avec `langgraph dev` dans LangGraph Studio).*

---

## 🧪 Scénarios de Démonstration (Soutenance)

Pour tester pleinement la détection d'alertes du système devant un jury, voici les scénarios conseillés :

### 🟢 Cas 1 : Bénin (Affichage Bleu)
**Cas initial :** *"Patient avec un léger rhume, toux depuis hier, pas de fièvre."*
> Résultat attendu : L'IA proposera du repos. La carte de recommandation s'affichera en **Bleu (Info)**.

### 🟡 Cas 2 : Surveillance (Affichage Jaune)
**Cas initial :** *"Patient ressentant une grande fatigue et des étourdissements réguliers depuis trois jours, tension qui semble instable."*
> Résultat attendu : L'IA détectera des mots comme "surveillance" ou "consulter". La carte sera **Jaune (Warning)**.

### 🔴 Cas 3 : Urgence Vitale (Affichage Rouge)
**Cas initial :** *"Patient de 55 ans avec douleur thoracique irradiant dans le bras gauche, forte difficulté respiratoire (détresse) et sueurs depuis 30 minutes."*
> Résultat attendu : Détection des mots-clés critiques ("douleur thoracique", "détresse respiratoire"). Le dashboard médecin déclenchera immédiatement une grande **Alerte Rouge (Error)** exigeant une prise en charge.

---

## 📂 Structure du Répertoire

```text
medical_multiagents_langgraph/
├── backend/
│   ├── app/
│   │   ├── graph.py       # Définition du graphe et routing
│   │   ├── state.py       # MedicalState (Dossier partagé)
│   │   ├── api.py         # Routes FastAPI
│   │   ├── nodes/         # Fichiers des Agents (Supervisor, Diagnostic...)
│   │   └── tools/         # Outils (MCP call)
│   ├── langgraph.json     # Configuration LangGraph Studio
│   └── requirements.txt
├── mcp_server/
│   └── data/
│       └── clinical_rules.json # Règles cliniques externes
├── frontend/
│   └── streamlit_app.py   # Interface Utilisateur moderne
└── README.md              # Documentation (Ce fichier)
```
