import pytest

from apps.trials.models import ClinicalTrial, ScreeningRun
from apps.trials.tasks import screen_cohort


@pytest.mark.django_db(transaction=True)
def test_screening_task_completes():
    trial = ClinicalTrial.objects.create(
        title="Diabetes Study",
        sponsor="Test Sponsor",
        eligibility_criteria={
            "min_age": 18,
            "max_age": 120,
            "include_snomed": [],
            "exclude_snomed": [],
        },
    )
    run = ScreeningRun.objects.create(trial=trial)

    screen_cohort(str(run.id))

    run.refresh_from_db()
    assert run.status == "COMPLETED"
