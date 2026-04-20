from django.contrib import admin

from .models import AnalysisResult, JobDescription, Resume

admin.site.register(Resume)
admin.site.register(JobDescription)
admin.site.register(AnalysisResult)
