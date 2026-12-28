from flask import Blueprint

faheem_bp = Blueprint(
    "sage",
    __name__,
    template_folder="templates",
    url_prefix="/sage",
)

MODE_INFO = {
    "id": "sage",
    "name": "Sage",
    "tagline": "Explain & Simplify",
    "description": "Paste any text or tricky question, and Sage will explain it in the style that works for you.",
    "icon": "🎓",
    "url_endpoint": "sage.index_page",
    "character_name": "Sage",
    "accent_color": "#22d3ee",
}

from . import routes  # noqa: E402,F401
