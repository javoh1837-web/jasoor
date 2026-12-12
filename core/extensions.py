"""Flask extension instances.

They live here (not inside create_app) so any module can do
`from core.extensions import db` without circular imports.

`python manage.py add <extension>` inserts code at the `# forge:` markers below -
please keep those comments.
"""

from flask_admin import Admin
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from .admin_views import SecureAdminIndexView

# forge:imports


db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()
admin = Admin(name="Admin", index_view=SecureAdminIndexView())
socketio = SocketIO()
limiter = Limiter(key_func=get_remote_address)
# forge:instances


def init_extensions(app):
    """Bind every extension to the application (called by create_app)."""
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "accounts.login"
    login_manager.login_message_category = "warning"
    csrf.init_app(app)
    admin.init_app(app)
    socketio.init_app(app, cors_allowed_origins=app.config["SOCKETIO_CORS_ORIGINS"])
    limiter.init_app(app)
    # forge:init
