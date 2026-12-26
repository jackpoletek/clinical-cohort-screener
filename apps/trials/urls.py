from django.urls import path

from apps.trials.views import ClinicalTrialListCreateView, CohortMatchListView, ExportScreeningView, ScreeningRunDetailView

from apps.trials.views import StartScreeningView

urlpatterns = [
    path("", ClinicalTrialListCreateView.as_view(), name="trial-list"),
    path(
        "screening-runs/<uuid:pk>/",
        ScreeningRunDetailView.as_view(),
        name="screening-run-detail",
    ),
    path(
        "<uuid:pk>/screen/",
        StartScreeningView.as_view(),
        name="start-screening",
    ),
    path(
        "<uuid:pk>/matches/",
        CohortMatchListView.as_view(),
        name="trial-matches",
    ),
    path(
        "screening-runs/<uuid:pk>/export/",
        ExportScreeningView.as_view(),
        name="export-screening",
    ),
]
