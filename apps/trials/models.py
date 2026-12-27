import uuid

from django.db import models

from apps.patients.models import Patient


class ClinicalTrial(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    sponsor = models.CharField(max_length=255)
    eligibility_criteria = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class ScreeningRun(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("RUNNING", "Running"),
        ("COMPLETED", "Completed"),
        ("FAILED", "Failed"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    trial = models.ForeignKey(
        ClinicalTrial, on_delete=models.CASCADE, related_name="screening_runs"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    matched_count = models.PositiveIntegerField(default=0)
    s3_export_key = models.CharField(max_length=512, blank=True, null=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.trial.title} ({self.status})"


class CohortMatch(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    screening_run = models.ForeignKey(
        ScreeningRun, on_delete=models.CASCADE, related_name="matches"
    )
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="trial_matches"
    )
    matched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["screening_run", "patient"], name="unique_patient_per_screening"
            ),
        ]
