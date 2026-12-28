from flask import Blueprint

# =========================================
# Blueprint الخاص بمود Genny (الاختبارات الذكية)
# =========================================
# كل الروابط داخل هذا المود تبدأ تلقائيًا بـ /genny
# مثال: /genny/  ,  /genny/quiz  ,  /genny/generate

genny_quiz_bp = Blueprint(
    "genny_quiz",
    __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path="/modes/genny_quiz/static",
    url_prefix="/genny",
)

# =========================================
# بيانات التعريف بالمود
# =========================================
# تُستخدم في الصفحة الرئيسية لمنصة Be Genius لعرض بطاقة هذا المود
# تلقائيًا، دون الحاجة لتعديل الصفحة الرئيسية كل مرة تُضيف مودًا جديدًا.

MODE_INFO = {
    "id": "genny_quiz",
    "name": "Genny",
    "tagline": "Smart Quizzes",
    "description": "Turn any lesson into an interactive quiz with the help of AI.",
    "icon": "🧠",
    "url_endpoint": "genny_quiz.index_page",
    "character_name": "Genny",
    "accent_color": "#7c3aed",
}

# الاستيراد في النهاية لتفادي الاستيراد الدائري (routes يحتاج genny_quiz_bp)
from . import routes  # noqa: E402,F401
