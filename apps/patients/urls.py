from django.urls import path

from apps.patients.views import PatientIngestionView, PatientListView

urlpatterns = [
    path("ingest/", PatientIngestionView.as_view(), name="patient-ingest"),
    path("", PatientListView.as_view(), name="patient-list"),
]
