from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.patients.models import Patient
from apps.patients.serializers import PatientIngestionSerializer, PatientSerializer
from apps.patients.services import ingest_patients


class PatientIngestionView(APIView):
    def post(self, request):
        serializer = PatientIngestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        patients = ingest_patients(serializer.validated_data["patients"])
        return Response(
            {"created": len(patients)},
            status=status.HTTP_201_CREATED
            )


class PatientListView(APIView):
    def get(self, request):
        patients = Patient.objects.prefetch_related("conditions").all()
        serializer = PatientSerializer(patients, many=True)
        return Response(serializer.data)
