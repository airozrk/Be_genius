from flask import render_template, jsonify, session, url_for, redirect

from . import compass_bp
from shared import stats as shared_stats


@compass_bp.route("/")
def index_page():
    data = shared_stats.get_stats(session)
    weak_types = shared_stats.get_weak_types(session, limit=5, min_attempts=2)

    overall_accuracy = 0
    if data["total_answered"] > 0:
        overall_accuracy = round(
            100 * data["total_correct"] / data["total_answered"]
        )

    # Build display-friendly rows sorted from weakest to strongest
    def build_rows(bucket):
        rows = []
        for name, values in bucket.items():
            accuracy = (
                round(100 * values["correct"] / values["total"])
                if values["total"] > 0 else 0
            )
            rows.append({
                "name": name,
                "correct": values["correct"],
                "total": values["total"],
                "accuracy": accuracy,
            })
        rows.sort(key=lambda r: r["accuracy"])
        return rows

    type_rows = build_rows(data["by_type"])
    difficulty_rows = build_rows(data["by_difficulty"])

    focus_query = ",".join(item["type"] for item in weak_types)

    return render_template(
        "compass/index.html",
        has_data=data["total_answered"] > 0,
        total_answered=data["total_answered"],
        total_correct=data["total_correct"],
        overall_accuracy=overall_accuracy,
        type_rows=type_rows,
        difficulty_rows=difficulty_rows,
        weak_types=weak_types,
        focus_query=focus_query,
    )


@compass_bp.route("/reset", methods=["POST"])
def reset_stats():
    shared_stats.clear_stats(session)
    return jsonify({"success": True})
