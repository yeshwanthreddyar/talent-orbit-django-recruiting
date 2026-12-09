from django import forms
from .models import Applicant, Job


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ("title", "team", "location", "description", "required_skills", "open")
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}


class ApplicantForm(forms.ModelForm):
    class Meta:
        model = Applicant
        fields = ("name", "email", "resume", "notes")
        widgets = {"resume": forms.Textarea(attrs={"rows": 9}), "notes": forms.Textarea(attrs={"rows": 3})}


class StageForm(forms.ModelForm):
    class Meta:
        model = Applicant
        fields = ("stage",)
