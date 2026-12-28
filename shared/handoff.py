"""
تمرير نص بسيط بين الأطوار عبر الـ session.
يُستخدم مثلاً عندما يستخرج "لمّاح" نصًا من ملف، ويريد المستخدم
إرساله مباشرة لمود آخر (فهيم أو الاختبارات) بدل النسخ واللصق يدويًا.
"""

SESSION_KEY = "be_genius_handoff_text"


def set_handoff(session, text):
    session[SESSION_KEY] = text
    session.modified = True


def pop_handoff(session):
    """يقرأ النص الممرَّر ويحذفه فورًا (استخدام لمرة واحدة)."""
    return session.pop(SESSION_KEY, "")
