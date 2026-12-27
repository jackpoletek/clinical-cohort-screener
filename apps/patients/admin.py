from django.contrib import admin

from apps.patients.models import ClinicalCondition, Patient

admin.site.register(Patient)
admin.site.register(ClinicalCondition)
