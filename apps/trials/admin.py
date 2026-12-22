from django.contrib import admin

from apps.trials.models import ClinicalTrial, ScreeningRun, CohortMatch

admin.site.register(ClinicalTrial)
admin.site.register(ScreeningRun)
admin.site.register(CohortMatch)
