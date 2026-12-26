from rest_framework import serializers
from apps.trials.models import ClinicalTrial, ScreeningRun
from apps.patients.serializers import PatientSerializer
from apps.trials.models import CohortMatch


class ClinicalTrialSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClinicalTrial
        fields = [
            "id",
            "title",
            "sponsor",
            "eligibility_criteria",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_eligibility_criteria(self, criteria):
        allowed = {"min_age", "max_age", "include_snomed", "exclude_snomed"}

        if not isinstance(criteria, dict):
            raise serializers.ValidationError("Criteria must be a JSON object.")

        if set(criteria) - allowed:
            raise serializers.ValidationError("Unknown eligibility criteria.")

        min_age = criteria.get("min_age", 18)
        max_age = criteria.get("max_age", 120)

        if (
            not isinstance(min_age, int)
            or isinstance(min_age, bool)
            or not isinstance(max_age, int)
            or isinstance(max_age, bool)
        ):
            raise serializers.ValidationError("Age limits must be integers.")

        if min_age < 0 or max_age > 120 or min_age > max_age:
            raise serializers.ValidationError("Invalid age range.")

        for field in ["include_snomed", "exclude_snomed"]:
            codes = criteria.get(field, [])

            if not isinstance(codes, list):
                raise serializers.ValidationError(f"{field} must be a list.")

            if any(not isinstance(code, str) or not code for code in codes):
                raise serializers.ValidationError(f"{field} contains an invalid code.")

        return criteria


class ScreeningRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScreeningRun
        fields = [
            "id",
            "trial",
            "status",
            "matched_count",
            "started_at",
            "completed_at",
        ]
        read_only_fields = fields


class CohortMatchSerializer(serializers.ModelSerializer):
    patient = PatientSerializer(read_only=True)

    class Meta:
        model = CohortMatch
        fields = ["id", "patient", "matched_at"]
