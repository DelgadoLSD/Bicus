from flask import Blueprint, current_app

bp = Blueprint("saude", __name__)


@bp.get("/saude")
def saude():
    """Health check do Render e do pipeline: responde se o app está no ar e qual commit roda."""
    return {"status": "ok", "versao": current_app.config["VERSAO"]}
