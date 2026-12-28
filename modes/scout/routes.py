import os
import json
import time
import traceback

from flask import render_template, request, jsonify, session, url_for, redirect
from google import genai
from google.genai import types

from . import scout_bp
from shared import handoff as shared_handoff


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)

SESSION_KEY = "scout_last_text"

MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB, safely under inline request limits

ALLOWED_MIME_TYPES = {
    "application/pdf": "pdf",
    "image/png": "image",
    "image/jpeg": "image",
    "audio/mpeg": "audio",
    "audio/mp3": "audio",
    "audio/wav": "audio",
    "audio/x-wav": "audio",
    "audio/mp4": "audio",
    "audio/x-m4a": "audio",
}


def generate_with_retry(contents, attempts=4):
    last_error = None

    for attempt in range(attempts):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=contents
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


@scout_bp.route("/")
def index_page():
    return render_template("scout/index.html")


@scout_bp.route("/process", methods=["POST"])
def process_file():
    uploaded_file = request.files.get("file")

    if uploaded_file is None or uploaded_file.filename == "":
        return jsonify({
            "success": False,
            "error": "Please choose a file first."
        }), 400

    mime_type = uploaded_file.mimetype

    if mime_type not in ALLOWED_MIME_TYPES:
        return jsonify({
            "success": False,
            "error": (
                "Unsupported file type. Scout currently supports "
                "PDF files, images (PNG/JPEG), and audio (MP3/WAV/M4A)."
            )
        }), 400

    file_bytes = uploaded_file.read()

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        return jsonify({
            "success": False,
            "error": "This file is too large. Please upload a file under 15 MB."
        }), 400

    prompt_text = """
You are "Scout", an assistant that reads study material for students.

Look at the attached file (it may be a document, an image of notes,
or an audio recording of a lecture).

1. Extract all the readable/spoken text content as faithfully as
   possible (transcribe audio, read text from the image or document).
2. Write a short summary (5-8 bullet points) of the key ideas.

Respond with ONLY valid JSON, no Markdown, in this exact format:
{
  "extracted_text": "...",
  "summary": "..."
}

Keep the same language as the source material. If the file contains
no readable educational content, say so clearly in "summary" and
leave "extracted_text" as an empty string.
"""

    try:
        file_part = types.Part.from_bytes(
            data=file_bytes,
            mime_type=mime_type
        )

        raw_response = generate_with_retry([file_part, prompt_text])

        cleaned = raw_response.strip()
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

        start_index = cleaned.find("{")
        end_index = cleaned.rfind("}")

        if start_index == -1 or end_index == -1:
            raise ValueError("Scout couldn't parse this file's content.")

        result = json.loads(cleaned[start_index:end_index + 1])

        extracted_text = result.get("extracted_text", "").strip()
        summary = result.get("summary", "").strip()

        if extracted_text:
            session[SESSION_KEY] = extracted_text
            session.modified = True

        return jsonify({
            "success": True,
            "extracted_text": extracted_text,
            "summary": summary,
            "has_text": bool(extracted_text),
        })

    except Exception:
        print("\n========== [scout] PROCESS ERROR ==========")
        traceback.print_exc()
        print("=============================================\n")

        return jsonify({
            "success": False,
            "error": "Couldn't process this file right now. Please try again."
        }), 500


@scout_bp.route("/send-to-genny")
def send_to_genny():
    text = session.get(SESSION_KEY, "")
    shared_handoff.set_handoff(session, text)
    return redirect(url_for("genny_quiz.index_page"))


@scout_bp.route("/send-to-sage")
def send_to_sage():
    text = session.get(SESSION_KEY, "")
    shared_handoff.set_handoff(session, text)
    return redirect(url_for("sage.index_page"))


@scout_bp.route("/send-to-memo")
def send_to_memo():
    text = session.get(SESSION_KEY, "")
    shared_handoff.set_handoff(session, text)
    return redirect(url_for("memo.index_page"))
