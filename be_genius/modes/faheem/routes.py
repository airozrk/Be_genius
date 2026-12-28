import os
import time
import traceback

from flask import render_template, request, jsonify, session
from google import genai

from . import faheem_bp
from shared import handoff as shared_handoff


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)


STYLE_INSTRUCTIONS = {
    "beginner": (
        "Explain this topic in a very simplified way, as if explaining "
        "to someone hearing about it for the first time. Use simple "
        "language and everyday examples, and avoid complex terms "
        "where possible."
    ),
    "summary": (
        "Summarize this topic into quick, direct bullet points. Focus "
        "only on the core ideas a student needs for a fast review "
        "before a test, without extra detail."
    ),
    "mindmap": (
        "Turn this topic into a text-based mind map. Start with one "
        "main title, then main branches under it, and smaller "
        "sub-points under each branch. Use clear hierarchical bullets "
        "and indentation instead of long paragraphs."
    ),
}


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
                "503", "429", "500", "502", "504",
                "UNAVAILABLE", "RESOURCE_EXHAUSTED",
                "INTERNAL", "OVERLOADED"
            ])

            if not temporary_error or attempt == attempts - 1:
                raise error

            time.sleep(2 ** attempt)

    raise last_error


@faheem_bp.route("/")
def index_page():
    prefill = shared_handoff.pop_handoff(session)
    if not prefill:
        prefill = request.args.get("text", "")

    return render_template("faheem/index.html", prefill=prefill)


@faheem_bp.route("/explain", methods=["POST"])
def explain():
    data = request.get_json() or {}

    text = data.get("text", "").strip()
    style = data.get("style", "beginner")

    if not text:
        return jsonify({
            "success": False,
            "error": "Please enter some text or a question first."
        }), 400

    instruction = STYLE_INSTRUCTIONS.get(
        style, STYLE_INSTRUCTIONS["beginner"]
    )

    prompt = f"""
You are "Sage", a calm and patient personal tutor who helps students
understand difficult lessons.

{instruction}

Write in the same language as the text below (if it's Arabic, answer
in Arabic; if English, answer in English).
Do not invent information that isn't in the text. If the text is very
short, explain the general concept it relates to as best you can.

Text or question:
{text}
"""

    try:
        explanation = generate_with_retry(prompt)

        return jsonify({
            "success": True,
            "explanation": explanation.strip()
        })

    except Exception:
        print("\n========== [sage] EXPLAIN ERROR ==========")
        traceback.print_exc()
        print("============================================\n")

        return jsonify({
            "success": False,
            "error": "Couldn't generate an explanation right now. Please try again shortly."
        }), 500
