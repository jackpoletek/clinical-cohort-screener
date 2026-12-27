import uuid

from django.db import models


class Patient(models.Model):
    SEX_CHOICES = [
        ("M", "Male"),
        ("F", "Female"),
        ("U", "Unknown"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nhs_number_hash = models.CharField(max_length=64, unique=True)
    date_of_birth = models.DateField(db_index=True)
    biological_sex = models.CharField(max_length=10, choices=SEX_CHOICES)
    gp_site_code = models.CharField(max_length=20, db_index=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.id)


class ClinicalCondition(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="conditions"
    )
    snomed_code = models.CharField(max_length=32, db_index=True)
    description = models.CharField(max_length=255)
    recorded_date = models.DateField()
    is_resolved = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=["snomed_code", "is_resolved"]),
        ]

    def __str__(self):
        return self.snomed_code
