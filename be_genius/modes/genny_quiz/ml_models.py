import os
import joblib


# =========================================
# مسارات النماذج (خاصة بمود Genny فقط)
# =========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

DIFFICULTY_MODEL_PATH = os.path.join(
    MODELS_DIR,
    "difficulty_model.pkl"
)

TYPE_MODEL_PATH = os.path.join(
    MODELS_DIR,
    "type_model.pkl"
)


# =========================================
# تحميل النماذج
# =========================================

difficulty_model = None
type_model = None


try:
    difficulty_model = joblib.load(
        DIFFICULTY_MODEL_PATH
    )

    print("[genny_quiz] Difficulty ML model loaded.")

except Exception as error:
    print("[genny_quiz] Could not load difficulty model:", error)


try:
    type_model = joblib.load(
        TYPE_MODEL_PATH
    )

    print("[genny_quiz] Question type ML model loaded.")

except Exception as error:
    print("[genny_quiz] Could not load question type model:", error)


# =========================================
# تحليل السؤال
# =========================================

def analyze_question(question, keywords=None):
    """
    question: نص السؤال
    keywords: قائمة كلمات مفتاحية أو نص
    """

    if keywords is None:
        keywords = []

    if isinstance(keywords, list):
        keywords_text = " ".join(
            str(keyword) for keyword in keywords
        )
    else:
        keywords_text = str(keywords)

    question_text = str(question)

    combined_text = (
        question_text
        + " KEYWORDS: "
        + keywords_text
    )

    difficulty = "Unknown"
    question_type = "General"

    if difficulty_model is not None:
        try:
            difficulty_prediction = (
                difficulty_model.predict(
                    [combined_text]
                )[0]
            )

            difficulty_names = {
                0: "Easy",
                1: "Medium",
                2: "Hard"
            }

            difficulty = difficulty_names.get(
                difficulty_prediction,
                str(difficulty_prediction)
            )

        except Exception as error:
            print(
                "[genny_quiz] Difficulty prediction error:",
                error
            )

    if type_model is not None:
        try:
            question_type = (
                type_model.predict(
                    [combined_text]
                )[0]
            )

        except Exception as error:
            print(
                "[genny_quiz] Question type prediction error:",
                error
            )

    return {
        "difficulty": difficulty,
        "type": question_type
    }
