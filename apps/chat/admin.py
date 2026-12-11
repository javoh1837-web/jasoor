from core.admin_views import SecureModelView
from core.extensions import admin, db

from .models import Chat

# The `admin_` endpoint prefix keeps Flask-Admin's blueprint name from clashing
# with this app's own blueprint ("chat").
admin.add_view(
    SecureModelView(
        Chat,
        db,
        name="Chat",
        endpoint="admin_chat",
        url="chat",
    )
)
