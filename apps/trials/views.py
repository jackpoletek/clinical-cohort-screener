from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import create_audit_log
from apps.trials.models import ClinicalTrial, CohortMatch, ScreeningRun
from apps.trials.serializers import (
    ClinicalTrialSerializer,
    CohortMatchSerializer,
    ScreeningRunSerializer,
)
from apps.trials.tasks import export_csv_to_s3, screen_cohort


class ClinicalTrialListCreateView(generics.ListCreateAPIView):
    queryset = ClinicalTrial.objects.all().order_by("-created_at")
    serializer_class = ClinicalTrialSerializer


class ScreeningRunDetailView(generics.RetrieveAPIView):
    queryset = ScreeningRun.objects.all()
    serializer_class = ScreeningRunSerializer


class StartScreeningView(APIView):
    def post(self, request, pk):
        trial = get_object_or_404(ClinicalTrial, pk=pk)

        run = ScreeningRun.objects.create(trial=trial, status="PENDING")
        actor = str(request.user.pk) if request.user.is_authenticated else "anonymous"

        create_audit_log(
            action="COHORT_SCREEN_TRIGGERED",
            resource_id=run.id,
            actor=actor,
        )

        transaction.on_commit(lambda: screen_cohort.delay(str(run.id)))

        return Response(
            {
                "screening_run_id": str(run.id),
                "status": run.status,
                "status_url": f"/api/v1/trials/screening-runs/{run.id}/",
            },
            status=status.HTTP_202_ACCEPTED,
        )


class CohortMatchListView(generics.ListAPIView):
    serializer_class = CohortMatchSerializer

    def get_queryset(self):
        trial_id = self.kwargs["pk"]

        return (
            CohortMatch.objects.filter(
                screening_run__trial_id=trial_id,
                screening_run__status=ScreeningRun.Status.COMPLETED
            )
            .select_related("patient", "screening_run")
            .prefetch_related("patient__conditions")
            .order_by("matched_at")
        )


class ExportScreeningView(APIView):
    def post(self, request, pk):
        run = get_object_or_404(ScreeningRun, pk=pk)

        if run.status != "COMPLETED":
            return Response(
                {"error": "Screening is not completed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        export_csv_to_s3.delay(str(run.id))

        return Response(
            {
                "message": "Export started.",
                "screening_run_id": str(run.id),
            },
            status=status.HTTP_202_ACCEPTED,
        )
