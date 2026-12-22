from django.contrib import admin

from apps.patients.models import Patient, ClinicalCondition

admin.site.register(Patient)
admin.site.register(ClinicalCondition)
