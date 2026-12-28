import os
import json
import time
import traceback
from datetime import date, timedelta

from flask import render_template, request, jsonify, session, url_for
from google import genai

from . import zaker_bp
from shared import handoff as shared_handoff


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)

SESSION_KEY = "memo_deck"

# Simplified Leitner system: each box has a number of days before the next review
BOX_INTERVALS_DAYS = {
    1: 0,   # reviewed again the same day
    2: 1,
    3: 3,
    4: 7,
    5: 15,
}
MAX_BOX = 5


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


def _today_str():
    return date.today().isoformat()


@zaker_bp.route("/")
def index_page():
    deck = session.get(SESSION_KEY, [])
    prefill = shared_handoff.pop_handoff(session)
    return render_template(
        "zaker/index.html", has_deck=bool(deck), prefill=prefill
    )


@zaker_bp.route("/generate", methods=["POST"])
def generate():
    data = request.get_json() or {}
    lesson = data.get("lesson", "").strip()

    if not lesson:
        return jsonify({
            "success": False,
            "error": "Please enter your lesson text first."
        }), 400

    prompt = f"""
You are a flashcard generator for students.

Read the lesson below and extract the most important terms,
concepts, or facts. Create between 8 and 14 flashcards.

Use the same language as the lesson.

Return ONLY valid JSON, no Markdown, no explanation outside the JSON.

Format:
[
  {{"term": "Term or question", "definition": "Short clear definition or answer"}}
]

Lesson:
{lesson}
"""

    try:
        raw_response = generate_with_retry(prompt)

        cleaned = raw_response.strip()
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

        start_index = cleaned.find("[")
        end_index = cleaned.rfind("]")

        if start_index == -1 or end_index == -1:
            raise ValueError("No valid flashcards were returned.")

        cards_raw = json.loads(cleaned[start_index:end_index + 1])

        if not isinstance(cards_raw, list) or len(cards_raw) == 0:
            raise ValueError("No flashcards were generated.")

        today = _today_str()
        deck = []

        for index, card in enumerate(cards_raw):
            if "term" not in card or "definition" not in card:
                continue

            deck.append({
                "id": index,
                "term": card["term"],
                "definition": card["definition"],
                "box": 1,
                "next_review": today,
            })

        if not deck:
            raise ValueError("The generated flashcards were invalid.")

        session[SESSION_KEY] = deck

        return jsonify({
            "success": True,
            "count": len(deck),
            "redirect": url_for("memo.review_page")
        })

    except Exception:
        print("\n========== [memo] GENERATE ERROR ==========")
        traceback.print_exc()
        print("=============================================\n")

        return jsonify({
            "success": False,
            "error": "Couldn't create flashcards right now. Please try again."
        }), 500


@zaker_bp.route("/review")
def review_page():
    if SESSION_KEY not in session:
        return render_template("zaker/review.html", no_deck=True)

    return render_template("zaker/review.html", no_deck=False)


@zaker_bp.route("/get-due-cards")
def get_due_cards():
    deck = session.get(SESSION_KEY)

    if not deck:
        return jsonify({
            "success": False,
            "error": "No flashcards yet."
        }), 404

    today = _today_str()

    due_cards = [
        card for card in deck
        if card["next_review"] <= today
    ]

    return jsonify({
        "success": True,
        "due_count": len(due_cards),
        "total_count": len(deck),
        "cards": due_cards,
    })


@zaker_bp.route("/answer-card", methods=["POST"])
def answer_card():
    data = request.get_json() or {}
    card_id = data.get("card_id")
    result = data.get("result")  # "forgot" | "hard" | "easy"

    deck = session.get(SESSION_KEY)

    if not deck:
        return jsonify({"success": False, "error": "No flashcards found."}), 404

    card = next((c for c in deck if c["id"] == card_id), None)

    if card is None:
        return jsonify({"success": False, "error": "Card not found."}), 404

    if result == "forgot":
        card["box"] = 1
    elif result == "hard":
        card["box"] = max(1, card["box"])  # stays in the same box
    else:  # "easy"
        card["box"] = min(MAX_BOX, card["box"] + 1)

    interval_days = BOX_INTERVALS_DAYS[card["box"]]
    card["next_review"] = (
        date.today() + timedelta(days=interval_days)
    ).isoformat()

    session[SESSION_KEY] = deck
    session.modified = True

    return jsonify({
        "success": True,
        "new_box": card["box"],
        "next_review": card["next_review"],
    })


@zaker_bp.route("/clear", methods=["POST"])
def clear_deck():
    session.pop(SESSION_KEY, None)
    return jsonify({"success": True})
