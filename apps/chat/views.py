from flask import Blueprint, render_template
from flask_login import login_required

bp = Blueprint("chat", __name__, url_prefix="/chat", template_folder="templates")


@bp.get("/")
@login_required
def index():
    return render_template("chat/index.html")
