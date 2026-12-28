import json
import os
import time
import traceback

from flask import render_template, request, jsonify, session, url_for
from google import genai

from . import genny_quiz_bp
from .ml_models import analyze_question
from shared import stats as shared_stats
from shared import handoff as shared_handoff


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)


def generate_with_retry(prompt, attempts=4):
    last_error = None

    for attempt in range(attempts):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response.text:
                raise Exception("Gemini returned an empty response")

            return response.text

        except Exception as error:
            last_error = error
            error_text = str(error).upper()

            temporary_error = any(word in error_text for word in [
                "503",
                "429",
                "500",
                "502",
                "504",
                "UNAVAILABLE",
                "RESOURCE_EXHAUSTED",
                "INTERNAL",
                "OVERLOADED"
            ])

            if not temporary_error or attempt == attempts - 1:
                raise error

            wait_time = 2 ** attempt

            print(
                f"[genny_quiz] Gemini is busy. "
                f"Retry {attempt + 1}/{attempts} "
                f"in {wait_time} seconds..."
            )

            time.sleep(wait_time)

    raise last_error


# =========================================
# Main mode page (lesson input)
# =========================================

@genny_quiz_bp.route("/")
def index_page():
    prefill = shared_handoff.pop_handoff(session)
    if not prefill:
        prefill = request.args.get("lesson", "")

    focus_param = request.args.get("focus", "")
    focus_types = [t.strip() for t in focus_param.split(",") if t.strip()]

    return render_template(
        "genny_quiz/index.html",
        prefill=prefill,
        focus_types=focus_types
    )


# =========================================
# Quiz page
# =========================================

@genny_quiz_bp.route("/quiz")
def quiz_page():
    if "quiz" not in session:
        return render_template(
            "genny_quiz/quiz.html",
            error="No quiz has been created yet."
        )

    return render_template("genny_quiz/quiz.html")


# =========================================
# Generate questions
# =========================================

@genny_quiz_bp.route("/generate", methods=["POST"])
def generate():
    data = request.get_json() or {}

    lesson = data.get("lesson", "").strip()
    premium = bool(data.get("premium", False))
    focus_types = data.get("focus_types") or []

    if not lesson:
        return jsonify({
            "success": False,
            "error": "Please enter your lesson text first."
        }), 400

    number_of_questions = 20 if premium else 10

    focus_instruction = ""
    if focus_types:
        focus_list = ", ".join(focus_types)
        focus_instruction = (
            f"\nThe student tends to struggle with these question "
            f"types: {focus_list}. Include more questions of these "
            f"types than usual (while still keeping some variety)."
        )

    prompt = f"""
You are an advanced educational quiz generator.

Generate exactly {number_of_questions} multiple-choice questions
based ONLY on the lesson below.

Use the same language as the lesson.
If the lesson is Arabic, write all questions and choices in Arabic.

Every question must have exactly 4 choices.
{focus_instruction}

Return ONLY valid JSON.
Do not use Markdown.
Do not write ```json.
Do not add any explanation outside the JSON.

The JSON format must be:

[
  {{
    "question": "Question text",
    "choices": [
      "Choice A",
      "Choice B",
      "Choice C",
      "Choice D"
    ],
    "answer": 0,
    "explanation": "Short explanation",
    "keywords": ["keyword1", "keyword2"]
  }}
]

Rules:
- answer must be an integer: 0, 1, 2, or 3.
- answer represents the index of the correct choice.
- Questions must be different from each other.
- Do not invent information outside the lesson.
- Include a mixture of easy, medium, and difficult questions.

Lesson:
{lesson}
"""

    try:
        raw_response = generate_with_retry(prompt)

        cleaned_response = raw_response.strip()

        cleaned_response = cleaned_response.replace("```json", "")
        cleaned_response = cleaned_response.replace("```", "")
        cleaned_response = cleaned_response.strip()

        start_index = cleaned_response.find("[")
        end_index = cleaned_response.rfind("]")

        if start_index == -1 or end_index == -1:
            raise ValueError(
                "Gemini did not return valid JSON:\n"
                + cleaned_response[:500]
            )

        cleaned_response = cleaned_response[start_index:end_index + 1]

        questions = json.loads(cleaned_response)

        if not isinstance(questions, list):
            raise ValueError(
                "The result returned by Gemini is not a list of questions."
            )

        if len(questions) == 0:
            raise ValueError(
                "No questions were generated."
            )

        for question in questions:
            if "question" not in question:
                raise ValueError("A question is missing its text.")

            if "choices" not in question:
                raise ValueError("A question is missing its choices.")

            if "answer" not in question:
                raise ValueError("A question is missing the correct answer.")

            if len(question["choices"]) != 4:
                raise ValueError(
                    "Every question must have exactly 4 choices."
                )

            analysis = analyze_question(
                question.get("question", ""),
                question.get("keywords", [])
            )

            question["difficulty"] = analysis["difficulty"]
            question["type"] = analysis["type"]

        session["quiz"] = questions

        return jsonify({
            "success": True,
            "redirect": url_for("genny_quiz.quiz_page")
        })

    except Exception:
        print("\n========== [genny_quiz] GENERATION ERROR ==========")
        traceback.print_exc()
        print("=====================================================\n")

        return jsonify({
            "success": False,
            "error": "Something went wrong while generating the questions. Please try again."
        }), 500


# =========================================
# Send questions to the browser without answers
# =========================================

@genny_quiz_bp.route("/get-quiz", methods=["GET"])
def get_quiz():
    questions = session.get("quiz")

    if not questions:
        return jsonify({
            "success": False,
            "error": "There's no active quiz right now."
        }), 404

    safe_questions = []

    for index, question in enumerate(questions):
        safe_questions.append({
            "id": index,
            "question": question.get("question", ""),
            "choices": question.get("choices", []),
            "difficulty": question.get("difficulty", "Unknown"),
            "type": question.get("type", "General")
        })

    return jsonify({
        "success": True,
        "questions": safe_questions
    })


# =========================================
# Check an answer
# =========================================

@genny_quiz_bp.route("/check-answer", methods=["POST"])
def check_answer():
    data = request.get_json() or {}

    question_id = data.get("question_id")
    selected_answer = data.get("answer")

    questions = session.get("quiz")

    if not questions:
        return jsonify({
            "success": False,
            "error": "The quiz session has expired."
        }), 404

    try:
        question_id = int(question_id)
        selected_answer = int(selected_answer)

    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "error": "Invalid answer."
        }), 400

    if question_id < 0 or question_id >= len(questions):
        return jsonify({
            "success": False,
            "error": "Question not found."
        }), 400

    if selected_answer not in [0, 1, 2, 3]:
        return jsonify({
            "success": False,
            "error": "Invalid choice."
        }), 400

    question = questions[question_id]

    correct_answer = int(question["answer"])

    is_correct = selected_answer == correct_answer

    # Record the answer in the shared stats (used by the Compass mode)
    shared_stats.record_answer(
        session,
        question.get("type"),
        question.get("difficulty"),
        is_correct
    )

    return jsonify({
        "success": True,
        "correct": is_correct,
        "correct_answer": correct_answer,
        "explanation": question.get(
            "explanation",
            "No explanation available for this question."
        )
    })


# =========================================
# Clear the quiz
# =========================================

@genny_quiz_bp.route("/clear-quiz", methods=["POST"])
def clear_quiz():
    session.pop("quiz", None)

    return jsonify({
        "success": True
    })
