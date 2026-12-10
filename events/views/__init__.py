"""View های اپ events؛ برای سازگاری با urls.py همه‌ی view ها اینجا export می‌شوند."""
from .catalog import event_detail, event_list, favorites
from .dashboard import dashboard
from .manage import event_create, event_delete, event_set_status, event_update
from .social import comment_add, comment_delete, like_toggle

__all__ = [
    "event_list", "event_detail", "favorites", "dashboard",
    "event_create", "event_update", "event_delete", "event_set_status",
    "like_toggle", "comment_add", "comment_delete",
]
