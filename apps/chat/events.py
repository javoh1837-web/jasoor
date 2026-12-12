import time

from flask_login import current_user
from flask_socketio import emit, join_room

from core.extensions import db, socketio

from .models import Chat, Message

_last_sent = {}


@socketio.on("connect")
def on_connect():
    if not current_user.is_authenticated:
        return False


@socketio.on("join")
def on_join(data):
    chat = db.session.get(Chat, int(data["chat_id"]))
    if chat is None:
        return
    join_room(f"chat:{chat.id}")


@socketio.on("message")
def on_message(data):
    text = (data.get("text") or "").strip()
    if not text or len(text) > 1000:
        return
    now = time.monotonic()
    if now - _last_sent.get(current_user.id, 0) < 0.5:
        return
    _last_sent[current_user.id] = now
    chat = db.session.get(Chat, int(data["chat_id"]))
    if chat is None:
        return
    msg = Message(chat_id=chat.id, user_id=current_user.id, text=text)
    db.session.add(msg)
    db.session.commit()
    emit(
        "message",
        {"user": current_user.display_name, "text": msg.text},
        to=f"chat:{chat.id}",
    )
