# Plan de présentation

## Slide 1 — Titre

Système multi-agents médical avec LangGraph

## Slide 2 — Contexte

Le projet vise à simuler un workflow d'orientation clinique préliminaire avec plusieurs agents intelligents.

## Slide 3 — Problématique

Comment automatiser une première synthèse clinique tout en gardant une validation humaine obligatoire par un médecin ?

## Slide 4 — Objectifs

- Recueillir les informations patient
- Poser 5 questions
- Produire une synthèse clinique préliminaire
- Ajouter une recommandation intermédiaire
- Intégrer une validation médecin
- Générer un rapport final

## Slide 5 — Architecture

Backend LangGraph + API FastAPI + MCP Server + Frontend Streamlit.

## Slide 6 — Agents

- Supervisor
- Diagnostic Agent
- Physician Review
- Report Agent

## Slide 7 — Workflow

START → Supervisor → Diagnostic Agent → Physician Review → Report Agent → END

## Slide 8 — Human-in-the-Loop

Le workflow s'interrompt pour attendre la réponse du patient et la validation du médecin.

## Slide 9 — MCP

Un serveur MCP fournit des règles générales d'orientation clinique utilisées par l'agent diagnostic.

## Slide 10 — API FastAPI

Présentation des routes obligatoires.

## Slide 11 — Interface utilisateur

Démonstration des 4 écrans : cas initial, questions, revue médecin, rapport final.

## Slide 12 — Tests

Cas respiratoire simple, cas avec signaux d'alerte, cas bénin.

## Slide 13 — Limites éthiques

Le système ne donne pas de diagnostic définitif et ne remplace pas une consultation médicale.

## Slide 14 — Conclusion

Le projet démontre l'utilisation de LangGraph pour construire une application multi-agents complète.
