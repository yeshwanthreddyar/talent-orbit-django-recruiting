from django.conf import settings
from django.db import models


class Job(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recruitment_jobs")
    title = models.CharField(max_length=120)
    team = models.CharField(max_length=100)
    location = models.CharField(max_length=100, blank=True)
    description = models.TextField(max_length=2400)
    required_skills = models.CharField(max_length=240, blank=True, help_text="Comma-separated skills")
    open = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ("-updated_at", "pk")
    def __str__(self):
        return self.title


class Applicant(models.Model):
    class Stage(models.TextChoices):
        NEW = "new", "New"
        REVIEW = "review", "In review"
        INTERVIEW = "interview", "Interview"
        CLOSED = "closed", "Closed"
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applicants")
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    resume = models.TextField(max_length=10000, help_text="Paste work history or project evidence only. Avoid sensitive personal information.")
    stage = models.CharField(max_length=20, choices=Stage.choices, default=Stage.NEW)
    notes = models.TextField(max_length=1600, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ("-updated_at",)
    def __str__(self):
        return self.name
