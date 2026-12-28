"""
وحدة مشتركة لتتبع أداء الطالب حسب نوع وصعوبة السؤال.

ملاحظة مهمة: بما أن المشروع لا يحتوي حاليًا على نظام تسجيل دخول حقيقي،
الإحصائيات تُخزَّن في session الخاصة بالمتصفح (تُمسح إذا مسح المستخدم
الكوكيز، أو استخدم متصفحًا آخر). هذا حل مؤقت مناسب للمرحلة الحالية،
وينبغي استبداله بقاعدة بيانات مرتبطة بحساب المستخدم لاحقًا.
"""

SESSION_KEY = "be_genius_stats"


def _empty_stats():
    return {
        "by_type": {},        # {"Analysis": {"correct": 2, "total": 5}, ...}
        "by_difficulty": {},  # {"Hard": {"correct": 1, "total": 3}, ...}
        "total_answered": 0,
        "total_correct": 0,
    }


def record_answer(session, question_type, difficulty, is_correct):
    """يُستدعى من مود الاختبارات بعد كل إجابة."""

    stats = session.get(SESSION_KEY) or _empty_stats()

    question_type = question_type or "General"
    difficulty = difficulty or "Unknown"

    for bucket_key, bucket_value in (
        ("by_type", question_type),
        ("by_difficulty", difficulty),
    ):
        bucket = stats[bucket_key].setdefault(
            bucket_value, {"correct": 0, "total": 0}
        )
        bucket["total"] += 1
        if is_correct:
            bucket["correct"] += 1

    stats["total_answered"] += 1
    if is_correct:
        stats["total_correct"] += 1

    session[SESSION_KEY] = stats
    session.modified = True


def get_stats(session):
    return session.get(SESSION_KEY) or _empty_stats()


def clear_stats(session):
    session.pop(SESSION_KEY, None)


def get_weak_types(session, limit=3, min_attempts=2):
    """
    يرجّع أضعف الأنواع (أقل نسبة نجاح) اللي عندها محاولات كافية
    لتكون النسبة ذات معنى.
    """

    stats = get_stats(session)
    scored = []

    for type_name, bucket in stats["by_type"].items():
        if bucket["total"] < min_attempts:
            continue

        accuracy = bucket["correct"] / bucket["total"]
        scored.append({
            "type": type_name,
            "accuracy": accuracy,
            "correct": bucket["correct"],
            "total": bucket["total"],
        })

    scored.sort(key=lambda item: item["accuracy"])

    return scored[:limit]
