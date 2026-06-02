# Rapport technique court

## 1. Présentation du projet

Ce projet consiste à concevoir une application multi-agents basée sur LangGraph afin de simuler un workflow d'orientation clinique préliminaire. L'application permet de recueillir des informations patient, de produire une synthèse clinique, d'intégrer une validation humaine par un médecin traitant, puis de générer un rapport final structuré.

Le système est strictement académique. Il ne remplace pas une consultation médicale et ne fournit pas de diagnostic définitif.

## 2. Objectifs

Les objectifs principaux sont :

- modéliser un workflow multi-agents avec LangGraph ;
- gérer un état partagé entre les agents ;
- utiliser des tools ;
- intégrer une étape Human-in-the-Loop ;
- exposer le graphe via une API FastAPI ;
- intégrer un outil via MCP ;
- connecter un frontend Streamlit ;
- tester le workflow dans LangGraph Studio.

## 3. Architecture générale

Le projet est organisé en quatre grandes parties :

1. Backend LangGraph : contient les agents, le graphe et l'état partagé.
2. API FastAPI : expose les routes de consultation.
3. MCP Server : fournit des règles générales d'orientation clinique.
4. Frontend Streamlit : permet à l'utilisateur de suivre le workflow.

## 4. Agents développés

### 4.1 Supervisor

Le Supervisor orchestre le workflow. Il analyse l'état partagé et décide de la prochaine étape : Diagnostic Agent, Physician Review, Report Agent ou fin du workflow.

### 4.2 Diagnostic Agent

Le Diagnostic Agent pose cinq questions successives au patient. Les réponses sont sauvegardées dans l'état du graphe. Après les cinq réponses, il produit une synthèse clinique préliminaire et déclenche une recommandation intermédiaire prudente.

### 4.3 Physician Review

Cette étape représente le médecin traitant. Elle utilise une interruption LangGraph afin de suspendre le workflow et attendre une intervention humaine. Le médecin lit la synthèse et ajoute une conduite à tenir.

### 4.4 Report Agent

Le Report Agent génère le rapport final structuré. Le rapport contient le cas initial, les questions/réponses, la synthèse clinique, la recommandation intermédiaire, la validation médecin et l'avertissement éthique.

## 5. État partagé

L'état partagé est défini dans `MedicalState`. Il contient notamment :

- `patient_case` ;
- `questions` ;
- `patient_answers` ;
- `question_count` ;
- `diagnostic_summary` ;
- `interim_care` ;
- `physician_treatment` ;
- `final_report`.

## 6. Human-in-the-Loop

Le Human-in-the-Loop est implémenté avec `interrupt`. Deux interruptions sont utilisées :

1. interruption patient pour chaque question ;
2. interruption médecin pour la validation médicale.

Cela permet d'arrêter temporairement le graphe et de le reprendre avec une réponse externe.

## 7. Intégration MCP

L'intégration MCP est réalisée avec un serveur local `clinical-guidelines`. Il expose l'outil :

```txt
get_clinical_guidelines
```

Cet outil retourne des règles générales depuis le fichier `clinical_rules.json`. Le Diagnostic Agent utilise ensuite ces règles pour produire une recommandation intermédiaire.

## 8. API FastAPI

L'API expose les routes suivantes :

- `POST /sessions/start` ;
- `POST /consultation/start` ;
- `POST /consultation/resume` ;
- `GET /consultation/{thread_id}` ;
- `GET /consultation/{thread_id}/report`.

La notion de `thread_id` permet de conserver l'état d'une consultation grâce au checkpointer de LangGraph.

## 9. Frontend

Le frontend est développé avec Streamlit. Il contient quatre écrans logiques :

1. saisie du cas initial patient ;
2. questions/réponses patient ;
3. revue médecin ;
4. rapport final.

## 10. Tests proposés

Trois scénarios sont proposés :

1. syndrome respiratoire simple ;
2. cas avec signaux d'alerte ;
3. cas bénin.

Pour chaque scénario, on vérifie :

- les cinq questions ;
- la recommandation intermédiaire ;
- la validation médecin ;
- la génération du rapport final.

## 11. Limites

Le système ne doit pas être utilisé pour prendre une décision médicale réelle. Les recommandations sont générales et prudentes. Le rôle du médecin traitant reste obligatoire dans le workflow.

## 12. Conclusion

Le projet montre comment utiliser LangGraph pour construire un workflow multi-agents avec état partagé, tools, interruptions humaines, API FastAPI, intégration MCP et frontend. Il répond aux exigences du cahier des charges tout en respectant le cadre pédagogique et éthique.
