from flask import Blueprint

scout_bp = Blueprint(
    "scout",
    __name__,
    template_folder="templates",
    url_prefix="/scout",
)

MODE_INFO = {
    "id": "scout",
    "name": "Scout",
    "tagline": "Files & Audio",
    "description": "Upload a PDF, an image of your notes, or a lecture recording, and Scout pulls out the text and summarizes it for you.",
    "icon": "🦊",
    "url_endpoint": "scout.index_page",
    "character_name": "Scout",
    "accent_color": "#34d399",
}

from . import routes  # noqa: E402,F401
