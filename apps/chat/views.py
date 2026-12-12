from flask import Blueprint, render_template
from flask_login import login_required

from .models import Message

bp = Blueprint("chat", __name__, url_prefix="/chat", template_folder="templates")


@bp.get("/")
@login_required
def index():
    messages = (
        Message.query.filter_by(chat_id=1).order_by(Message.id.desc()).limit(50).all()
    )
    messages.reverse()
    return render_template("chat/index.html", messages=messages)
