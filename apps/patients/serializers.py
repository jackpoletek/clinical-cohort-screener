from rest_framework import serializers

from apps.patients.models import Patient, ClinicalCondition


class ClinicalConditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClinicalCondition
        fields = [
            "snomed_code",
            "description",
            "recorded_date",
            "is_resolved",
        ]


class PatientSerializer(serializers.ModelSerializer):
    conditions = ClinicalConditionSerializer(many=True, read_only=True)

    class Meta:
        model = Patient
        fields = [
            "id",
            "nhs_number_hash",
            "date_of_birth",
            "biological_sex",
            "gp_site_code",
            "is_active",
            "conditions",
        ]
        read_only_fields = ["id"]


class PatientIngestionSerializer(serializers.Serializer):
    patients = serializers.ListField(child=serializers.DictField(),
                                     allow_empty=False)

    def validate_patients(self, patients):
        required = [
            "nhs_number_hash",
            "date_of_birth",
            "biological_sex",
            "gp_site_code",
        ]

        for patient in patients:
            for field in required:
                if field not in patient:
                    raise serializers.ValidationError(f"Missing field: {field}")

            if len(patient["nhs_number_hash"]) != 64:
                raise serializers.ValidationError(
                    "Patient identifier must be a SHA-256 hash."
                )

            if patient["biological_sex"] not in ["M", "F", "U"]:
                raise serializers.ValidationError("Invalid biological sex.")

        return patients
