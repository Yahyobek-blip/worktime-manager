from django.contrib.auth.decorators import user_passes_test
from .models import AuditLog

def in_group(user, group_name: str) -> bool:
    return user.is_authenticated and user.groups.filter(name=group_name).exists()

def group_required(group_name: str):
    return user_passes_test(lambda u: in_group(u, group_name))

def log_action(user, action: str, target: str):
    try:
        AuditLog.objects.create(actor=user, action=action, target=target)
    except Exception:
        pass