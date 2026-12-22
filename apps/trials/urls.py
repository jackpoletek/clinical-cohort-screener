from django.urls import path

from apps.trials.views import ClinicalTrialListCreateView, ScreeningRunDetailView

urlpatterns = [
    path("", ClinicalTrialListCreateView.as_view(), name="trial-list"),
    path(
        "screening-runs/<uuid:pk>/",
        ScreeningRunDetailView.as_view(),
        name="screening-run-detail",
    ),
]
