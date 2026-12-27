from django.db import transaction

from apps.patients.models import ClinicalCondition, Patient


@transaction.atomic
def ingest_patients(records):
    patients = []
    conditions = []

    for record in records:
        patient = Patient(
            nhs_number_hash=record["nhs_number_hash"],
            date_of_birth=record["date_of_birth"],
            biological_sex=record["biological_sex"],
            gp_site_code=record["gp_site_code"],
        )
        patients.append(patient)

        for cond in record.get("conditions", []):
            conditions.append(
                ClinicalCondition(
                    patient=patient,
                    snomed_code=cond["snomed_code"],
                    description=cond["description"],
                    recorded_date=cond["recorded_date"],
                    is_resolved=cond.get("is_resolved", False),
                )
            )

    created_patients = Patient.objects.bulk_create(patients, batch_size=500)
    patients_by_hash = {p.nhs_number_hash: p for p in created_patients}

    for condition in conditions:
        condition.patient = patients_by_hash[condition.patient.nhs_number_hash]

    if conditions:
        ClinicalCondition.objects.bulk_create(conditions, batch_size=500)

    return created_patients
