import re
from bson import ObjectId


SLUG_RE = re.compile(r"[^a-z0-9]+")


def require_fields(data, fields):
    missing = [field for field in fields if not str(data.get(field, "")).strip()]
    if missing:
        raise ValueError(f"Missing required field(s): {', '.join(missing)}")


def is_valid_object_id(value):
    return ObjectId.is_valid(str(value))


def to_object_id(value, field_name="id"):
    if not is_valid_object_id(value):
        raise ValueError(f"Invalid {field_name}")
    return ObjectId(str(value))


def clean_tags(tags):
    if isinstance(tags, str):
        tags = [tag.strip() for tag in tags.split(",")]
    if not isinstance(tags, list):
        return []
    cleaned = []
    for tag in tags:
        label = str(tag).strip()
        if label and label.lower() not in [existing.lower() for existing in cleaned]:
            cleaned.append(label[:40])
    return cleaned[:10]


def slugify(value):
    value = value.strip().lower()
    value = SLUG_RE.sub("-", value).strip("-")
    return value[:80] or "community"


def pagination_args(args, default_per_page=20, max_per_page=50):
    page = max(int(args.get("page", 1)), 1)
    per_page = min(max(int(args.get("per_page", default_per_page)), 1), max_per_page)
    return page, per_page
