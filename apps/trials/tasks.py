import logging
from uuid import UUID
import uuid

from celery import shared_task
from django.db import transaction
from django.utils import timezone
from django.conf import settings

from apps.trials.storage import upload_report
from apps.audit.services import create_audit_log
from apps.trials.models import CohortMatch, ScreeningRun
from apps.trials.services import get_eligible_patients, create_cohort_csv

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def screen_cohort(self, screening_run_id):
    run_id = UUID(str(screening_run_id))

    with transaction.atomic():
        run = (
            ScreeningRun.objects.select_related("trial")
            .select_for_update()
            .get(pk=run_id)
        )

        if run.status == "COMPLETED":
            return run.matched_count

        criteria = run.trial.eligibility_criteria
        run.status = "RUNNING"
        run.started_at = timezone.now()
        run.save(update_fields=["status", "started_at"])

    try:
        patients = get_eligible_patients(criteria)

        with transaction.atomic():
            run = ScreeningRun.objects.select_for_update().get(pk=run_id)

            if run.status == "COMPLETED":
                return run.matched_count

            CohortMatch.objects.filter(screening_run=run).delete()

            matches = [
                CohortMatch(screening_run=run, patient_id=patient_id)
                for patient_id in patients.values_list("id", flat=True)
            ]

            if matches:
                CohortMatch.objects.bulk_create(matches, batch_size=500)

            run.matched_count = len(matches)
            run.status = "COMPLETED"
            run.completed_at = timezone.now()
            run.save(update_fields=["matched_count", "status", "completed_at"])

            transaction.on_commit(
                lambda: create_audit_log(
                    action="COHORT_SCREEN_COMPLETED",
                    resource_id=run.id,
                    metadata={"matched_count": run.matched_count},
                )
            )

        return run.matched_count

    except Exception:
        logger.exception("Cohort screening failed")
        ScreeningRun.objects.filter(pk=run_id, status="RUNNING").update(
            status="FAILED",
            completed_at=timezone.now(),
        )
        raise


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def export_csv_to_s3(screening_run_id):
    run = ScreeningRun.objects.get(pk=screening_run_id)

    if run.status != "COMPLETED":
        raise ValueError("Screening must be completed before export.")

    if run.s3_export_key:
        return run.s3_export_key

    content = create_cohort_csv(run)
    key = f"screening-reports/{run.id}/{uuid.uuid4()}.csv"

    upload_report(content.encode("utf-8"), key)

    run.s3_export_key = key
    run.save(update_fields=["s3_export_key"])

    create_audit_log(
        action="CSV_EXPORTED",
        resource_id=run.id,
        metadata={"s3_key": key},
    )

    return key
