from datetime import date

from django.db.models import Exists, OuterRef

from apps.patients.models import ClinicalCondition, Patient


def get_eligible_patients(criteria):
    today = date.today()

    min_age = criteria.get("min_age", 18)
    max_age = criteria.get("max_age", 120)

    latest_birth_date = date(today.year - min_age, today.month, min(today.day, 28))
    earliest_birth_date = date(
        today.year - max_age - 1, today.month, min(today.day, 28)
    )

    patients = Patient.objects.filter(
        is_active=True,
        date_of_birth__lte=latest_birth_date,
        date_of_birth__gt=earliest_birth_date,
    )

    included_codes = criteria.get("include_snomed", [])
    excluded_codes = criteria.get("exclude_snomed", [])

    if included_codes:
        included_condition = ClinicalCondition.objects.filter(
            patient=OuterRef("pk"),
            snomed_code__in=included_codes,
            is_resolved=False,
        )
        patients = patients.filter(Exists(included_condition))

    if excluded_codes:
        excluded_condition = ClinicalCondition.objects.filter(
            patient=OuterRef("pk"),
            snomed_code__in=excluded_codes,
            is_resolved=False,
        )
        patients = patients.filter(~Exists(excluded_condition))

    return patients.distinct()
