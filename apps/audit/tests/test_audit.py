import pytest

from apps.audit.models import AuditLog


@pytest.mark.django_db
def test_audit_record_cannot_be_updated():
    record = AuditLog.objects.create(
        action="TEST_ACTION",
        resource_id="12345678-1234-5678-1234-567812345678",
    )

    record.action = "CHANGED"

    with pytest.raises(ValueError):
        record.save()


@pytest.mark.django_db
def test_audit_record_cannot_be_deleted():
    record = AuditLog.objects.create(
        action="TEST_ACTION",
        resource_id="12345678-1234-5678-1234-567812345678",
    )

    with pytest.raises(ValueError):
        record.delete()
