from apps.audit.models import AuditLog


def create_audit_log(action, resource_id, actor="system", metadata=None):
    return AuditLog.objects.create(
        action=action,
        actor=actor,
        resource_id=resource_id,
        metadata=metadata or {},
    )
