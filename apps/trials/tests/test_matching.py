import pytest

from apps.patients.tests.factories import (
    ClinicalConditionFactory,
    PatientFactory,
)
from apps.trials.services import get_eligible_patients


@pytest.mark.django_db
def test_patient_with_matching_conditions_is_selected():
    patient = PatientFactory()
    ClinicalConditionFactory(patient=patient, snomed_code="44054006")

    criteria = {
        "min_age": 40,
        "max_age": 65,
        "include_snomed": ["44054006"],
        "exclude_snomed": [],
    }

    results = get_eligible_patients(criteria)

    assert results.filter(id=patient.id).exists()


@pytest.mark.django_db
def test_patient_with_excluded_condition_is_not_selected():
    patient = PatientFactory()
    ClinicalConditionFactory(patient=patient, snomed_code="230690007")

    criteria = {
        "min_age": 40,
        "max_age": 65,
        "include_snomed": [],
        "exclude_snomed": ["230690007"],
    }

    results = get_eligible_patients(criteria)

    assert not results.filter(id=patient.id).exists()
