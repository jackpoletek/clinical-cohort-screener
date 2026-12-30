from apps.patients.models import Patient
from apps.patients.tests.factories import PatientFactory


def test_patient_list_returns_patients(auth_client):
    patient = PatientFactory()

    response = auth_client.get("/api/v1/patients/")

    assert response.status_code == 200
    assert response.data[0]["id"] == str(patient.id)


def test_patient_ingestion_creates_patient(auth_client):
    response = auth_client.post(
        "/api/v1/patients/ingest/",
        {
            "patients": [
                {
                    "nhs_number_hash": "a" * 64,
                    "date_of_birth": "1980-05-10",
                    "biological_sex": "F",
                    "gp_site_code": "GP-1001",
                    "conditions": [],
                }
            ]
        },
        format="json",
    )

    assert response.status_code == 201
    assert Patient.objects.filter(nhs_number_hash="a" * 64).exists()
