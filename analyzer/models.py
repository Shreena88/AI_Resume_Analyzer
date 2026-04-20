from django.db import models


class Resume(models.Model):
    id = models.AutoField(primary_key=True)
    file = models.FileField(upload_to='resumes/')
    extracted_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class JobDescription(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    description = models.TextField(max_length=10000)


class AnalysisResult(models.Model):
    id = models.AutoField(primary_key=True)
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE)
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE)
    score = models.DecimalField(max_digits=5, decimal_places=2)
    suggestions = models.JSONField()
