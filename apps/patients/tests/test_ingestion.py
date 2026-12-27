import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.patients.models import Patient
from apps.patients.tests.factories import PatientFactory

User = get_user_model()


@pytest.fixture
def auth_client(db):
    user = User.objects.create_user(username="testuser", password="password123")
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def test_patient_list_returns_patients(auth_client):
    patient = PatientFactory()

    response = auth_client.get("/api/v1/patients/")

    assert response.status_code == 200
    assert response.data[0]["id"] == str(patient.id)


def test_patient_ingestion_creates_patient(auth_client):
    payload = {
        "patients": [
            {
                "nhs_number_hash": "a" * 64,
                "date_of_birth": "1980-05-10",
                "biological_sex": "F",
                "gp_site_code": "GP-1001",
                "conditions": [],
            }
        ]
    }

    response = auth_client.post("/api/v1/patients/ingest/", payload, format="json")

    assert response.status_code == 201
    assert Patient.objects.count() == 1
