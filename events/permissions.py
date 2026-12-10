def can_manage_event(user, event):
    if not user.is_authenticated:
        return False
    return user.is_admin_role or (user.is_organizer_role and event.organizer_id == user.id)
