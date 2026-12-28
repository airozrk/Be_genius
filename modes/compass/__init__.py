from flask import Blueprint

compass_bp = Blueprint(
    "compass",
    __name__,
    template_folder="templates",
    url_prefix="/compass",
)

MODE_INFO = {
    "id": "compass",
    "name": "Compass",
    "tagline": "Progress & Weak Spots",
    "description": "See how you're doing across question types and difficulty, and let Compass point you to what needs more practice.",
    "icon": "🧭",
    "url_endpoint": "compass.index_page",
    "character_name": "Compass",
    "accent_color": "#fb7185",
}

from . import routes  # noqa: E402,F401
