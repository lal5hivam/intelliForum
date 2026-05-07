from app.ai.moderation_service import delete_content, get_flagged_content, set_content_status


def flagged_content():
    return get_flagged_content()


def hide_content(target_type, target_id):
    return set_content_status(target_type, target_id, "hidden")


def restore_content(target_type, target_id):
    return set_content_status(target_type, target_id, "active")


def remove_content(target_type, target_id):
    return delete_content(target_type, target_id)
