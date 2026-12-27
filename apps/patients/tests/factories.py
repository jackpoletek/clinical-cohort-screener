from datetime import date, timedelta

import factory

from apps.patients.models import ClinicalCondition, Patient


class PatientFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Patient

    nhs_number_hash = factory.Faker("sha256")
    date_of_birth = factory.LazyFunction(
        lambda: date.today() - timedelta(days=50 * 365)
    )
    biological_sex = "M"
    gp_site_code = "GP-1001"


class ClinicalConditionFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ClinicalCondition

    patient = factory.SubFactory(PatientFactory)
    snomed_code = "44054006"
    description = "Type 2 Diabetes"
    recorded_date = factory.LazyFunction(date.today)
    is_resolved = False
