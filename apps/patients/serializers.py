from rest_framework import serializers

from apps.patients.models import ClinicalCondition, Patient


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
    patients = serializers.ListField(
        child=serializers.DictField(),
        allow_empty=False,
        max_length=1000,
    )

    def validate_patients(self, patients):
        required_fields = {
            "nhs_number_hash",
            "date_of_birth",
            "biological_sex",
            "gp_site_code",
        }
        required_condition_fields = {
            "snomed_code",
            "description",
            "recorded_date",
        }

        for patient in patients:
            missing = required_fields - patient.keys()
            if missing:
                raise serializers.ValidationError(
                    f"Missing fields: {', '.join(missing)}"
                )

            nhs_hash = patient["nhs_number_hash"]
            if not isinstance(nhs_hash, str) or len(nhs_hash) != 64:
                raise serializers.ValidationError(
                    "Patient hash must be a 64-character string."
                )

            if patient["biological_sex"] not in {"M", "F", "U"}:
                raise serializers.ValidationError("Invalid biological sex.")

            conditions = patient.get("conditions", [])
            if not isinstance(conditions, list):
                raise serializers.ValidationError("Conditions must be a list.")

            for condition in conditions:
                if not isinstance(condition, dict):
                    raise serializers.ValidationError("Invalid condition format.")

                missing_cond = required_condition_fields - condition.keys()
                if missing_cond:
                    raise serializers.ValidationError(
                        f"Missing condition fields: {', '.join(missing_cond)}"
                    )

        return patients
