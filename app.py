import os

from flask import Flask, render_template
from dotenv import load_dotenv

load_dotenv()


def create_app():
    app = Flask(__name__)

    app.secret_key = os.getenv(
        "FLASK_SECRET_KEY",
        "be-genius-secret-key-change-this"
    )

    # =====================================
    # تسجيل المودات (Blueprints)
    # =====================================
    # كل مود جديد يُضاف هنا بسطرين فقط:
    # 1) استيراد الـ blueprint وبيانات التعريف (MODE_INFO)
    # 2) تسجيله + إضافته إلى قائمة app.config["MODES"]

    modes_registry = []

    from modes.genny_quiz import genny_quiz_bp, MODE_INFO as genny_quiz_info
    app.register_blueprint(genny_quiz_bp)
    modes_registry.append(genny_quiz_info)

    from modes.faheem import faheem_bp, MODE_INFO as faheem_info
    app.register_blueprint(faheem_bp)
    modes_registry.append(faheem_info)

    from modes.zaker import zaker_bp, MODE_INFO as zaker_info
    app.register_blueprint(zaker_bp)
    modes_registry.append(zaker_info)

    from modes.scout import scout_bp, MODE_INFO as scout_info
    app.register_blueprint(scout_bp)
    modes_registry.append(scout_info)

    from modes.compass import compass_bp, MODE_INFO as compass_info
    app.register_blueprint(compass_bp)
    modes_registry.append(compass_info)

    # مثال لإضافة مود مستقبلي (فقط كتوضيح، غير مفعّل):
    # from modes.some_other_mode import some_other_bp, MODE_INFO as some_other_info
    # app.register_blueprint(some_other_bp)
    # modes_registry.append(some_other_info)

    app.config["MODES"] = modes_registry

    # =====================================
    # الصفحة الرئيسية لمنصة Be Genius
    # =====================================

    @app.route("/")
    def home():
        return render_template("home.html", modes=app.config["MODES"])

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
