from flask import g

from apps.chat.models import Chat, Message
from core.extensions import db, socketio


def test_chat_requires_login(client):
    response = client.get("/chat/")
    assert response.status_code == 302
    assert "/accounts/login" in response.headers["Location"]


def _registered_client(app, email, username):
    flask_client = app.test_client()
    flask_client.post(
        "/accounts/register",
        data={"email": email, "username": username, "password": "s3cret-pass"},
    )
    return flask_client  # registering also logs the client in


def test_message_reaches_other_user_and_is_saved(app):
    db.session.add(Chat(name="General"))
    db.session.commit()

    alice = socketio.test_client(
        app, flask_test_client=_registered_client(app, "a@example.com", "alice")
    )
    bob = socketio.test_client(
        app, flask_test_client=_registered_client(app, "b@example.com", "bob")
    )
    alice.emit("join", {"chat_id": 1})
    bob.emit("join", {"chat_id": 1})
    bob.get_received()  # discard anything received so far

    g.pop(
        "_login_user", None
    )  # forget the cached user so Alice's own session is loaded
    alice.emit("message", {"chat_id": 1, "text": "hello"})

    received = bob.get_received()
    assert received[0]["name"] == "message"
    assert received[0]["args"] == {"user": "alice", "text": "hello"}
    assert Message.query.count() == 1
