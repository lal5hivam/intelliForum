from flask import Blueprint

from app.admin import services
from app.utils.decorators import role_required
from app.utils.response import success


admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/flagged")
@role_required("admin", "moderator")
def flagged():
    return success(services.flagged_content())


@admin_bp.post("/content/<target_type>/<target_id>/hide")
@role_required("admin", "moderator")
def hide(target_type, target_id):
    return success(services.hide_content(target_type, target_id))


@admin_bp.post("/content/<target_type>/<target_id>/restore")
@role_required("admin", "moderator")
def restore(target_type, target_id):
    return success(services.restore_content(target_type, target_id))


@admin_bp.delete("/content/<target_type>/<target_id>")
@role_required("admin", "moderator")
def remove(target_type, target_id):
    return success(services.remove_content(target_type, target_id))
