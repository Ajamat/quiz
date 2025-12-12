import frappe

@frappe.whitelist(allow_guest=True)
def get_quiz_questions(limit=10):
    """
    Fetch quiz questions with their options.
    """
    questions = frappe.get_all(
        "Quiz Question",
        filters={"is_active": 1},
        fields=["name", "question", "question_title_hindi"],
        limit=limit
    )

    result = []
    for q in questions:
        options = frappe.get_all(
            "Quiz Option",
            filters={"parent": q.name},
            fields=["option_text", "is_correct"]
        )
        result.append({
            "question": q.question,
            "question_hindi": q.question_title_hindi,
            "options": [o.option_text for o in options],
            "correctIndex": next(
                (i for i, o in enumerate(options) if o.is_correct), -1
            )
        })

    return result
