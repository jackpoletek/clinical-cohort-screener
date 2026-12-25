from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.trials.models import ClinicalTrial, ScreeningRun
from apps.trials.serializers import ClinicalTrialSerializer, ScreeningRunSerializer
from apps.trials.tasks import screen_cohort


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
        transaction.on_commit(lambda: screen_cohort.delay(str(run.id)))

        return Response(
            {
                "screening_run_id": str(run.id),
                "status": run.status,
                "status_url": f"/api/v1/trials/screening-runs/{run.id}/",
            },
            status=status.HTTP_202_ACCEPTED,
        )
