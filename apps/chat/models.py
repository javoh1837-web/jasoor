from core.extensions import db
from core.mixins import TimestampMixin


class Chat(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)

    def __repr__(self):
        return f"<Chat {self.id} {self.name!r}>"


class Message(TimestampMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chat_id = db.Column(db.ForeignKey("chat.id"), nullable=False, index=True)
    user_id = db.Column(db.ForeignKey("users.id"), nullable=False)
    text = db.Column(db.String(1000), nullable=False)

    chat = db.relationship("Chat", backref="messages")
    user = db.relationship("User")
