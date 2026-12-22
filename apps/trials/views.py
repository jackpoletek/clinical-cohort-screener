from rest_framework import generics

from apps.trials.models import ClinicalTrial, ScreeningRun
from apps.trials.serializers import ClinicalTrialSerializer, ScreeningRunSerializer


class ClinicalTrialListCreateView(generics.ListCreateAPIView):
    queryset = ClinicalTrial.objects.all().order_by("-created_at")
    serializer_class = ClinicalTrialSerializer


class ScreeningRunDetailView(generics.RetrieveAPIView):
    queryset = ScreeningRun.objects.all()
    serializer_class = ScreeningRunSerializer
