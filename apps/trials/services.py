import csv
import io
from datetime import date

from django.db.models import Exists, OuterRef

from apps.patients.models import ClinicalCondition, Patient
from apps.trials.models import CohortMatch


def get_eligible_patients(criteria):
    today = date.today()

    min_age = criteria.get("min_age", 18)
    max_age = criteria.get("max_age", 120)

    def birthday_limit(age):
        try:
            return today.replace(year=today.year - age)
        except ValueError:
            return today.replace(year=today.year - age, day=28)

    youngest_birth_date = birthday_limit(min_age)
    oldest_birth_date = birthday_limit(max_age + 1)

    patients = Patient.objects.filter(
        is_active=True,
        date_of_birth__lte=youngest_birth_date,
        date_of_birth__gt=oldest_birth_date,
    )

    included_codes = criteria.get("include_snomed", [])
    excluded_codes = criteria.get("exclude_snomed", [])

    if included_codes:
        condition = ClinicalCondition.objects.filter(
            patient=OuterRef("pk"),
            snomed_code__in=included_codes,
            is_resolved=False,
        )
        patients = patients.filter(Exists(condition))

    if excluded_codes:
        condition = ClinicalCondition.objects.filter(
            patient=OuterRef("pk"),
            snomed_code__in=excluded_codes,
            is_resolved=False,
        )
        patients = patients.filter(~Exists(condition))

    return patients


def create_cohort_csv(screening_run):
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(
        [
            "patient_id",
            "date_of_birth",
            "biological_sex",
            "gp_site_code",
        ]
    )

    rows = CohortMatch.objects.filter(screening_run=screening_run).values_list(
        "patient__id",
        "patient__date_of_birth",
        "patient__biological_sex",
        "patient__gp_site_code",
    )

    writer.writerows(rows)

    return output.getvalue()
