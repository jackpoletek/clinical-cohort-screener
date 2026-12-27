from django.contrib import admin

from apps.trials.models import ClinicalTrial, CohortMatch, ScreeningRun

admin.site.register(ClinicalTrial)
admin.site.register(ScreeningRun)
admin.site.register(CohortMatch)
