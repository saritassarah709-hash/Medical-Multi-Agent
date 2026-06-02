from uuid import uuid4
from langgraph.types import Command
from app.graph import graph


def get_interrupt(result):
    interrupts = result.get("__interrupt__", []) if isinstance(result, dict) else []
    if not interrupts:
        return None
    return getattr(interrupts[0], "value", interrupts[0])


def main():
    thread_id = str(uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    patient_case = input("Décrivez le cas patient : ")
    result = graph.invoke(
        {
            "thread_id": thread_id,
            "patient_case": patient_case,
            "questions": [],
            "patient_answers": [],
            "question_count": 0,
        },
        config=config,
    )

    while True:
        interruption = get_interrupt(result)
        if not interruption:
            break

        print("\n--- INTERRUPTION ---")
        print(interruption)

        if interruption.get("type") == "patient_question":
            answer = input("Réponse patient : ")
            result = graph.invoke(Command(resume={"answer": answer}), config=config)
        elif interruption.get("type") == "physician_review":
            treatment = input("Validation/conduite médecin : ")
            result = graph.invoke(Command(resume={"treatment": treatment}), config=config)
        else:
            content = input("Réponse : ")
            result = graph.invoke(Command(resume=content), config=config)

    final_state = graph.get_state(config).values
    print("\n====== RAPPORT FINAL ======")
    print(final_state.get("final_report", "Aucun rapport généré"))


if __name__ == "__main__":
    main()
