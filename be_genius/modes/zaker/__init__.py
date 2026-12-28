from flask import Blueprint

zaker_bp = Blueprint(
    "memo",
    __name__,
    template_folder="templates",
    url_prefix="/memo",
)

MODE_INFO = {
    "id": "memo",
    "name": "Memo",
    "tagline": "Smart Flashcards",
    "description": "Turn your lesson into review flashcards, and Memo reminds you to review them at just the right time.",
    "icon": "🐿️",
    "url_endpoint": "memo.index_page",
    "character_name": "Memo",
    "accent_color": "#fbbf24",
}

from . import routes  # noqa: E402,F401
