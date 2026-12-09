from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from workspace.models import Applicant, Job


class Command(BaseCommand):
    help = "Create a demo recruiter and a fictional hiring pipeline."
    def handle(self, *args, **options):
        user, created = get_user_model().objects.get_or_create(username="orbit-demo")
        if created:
            user.set_password("OrbitDemo-2027!")
            user.save()
        specs = [
            ("Backend Developer", "Engineering", "Bengaluru / Hybrid",
             "Develop Django services, shape REST APIs, and write tests around real user workflows.", "Django, Python, REST APIs, pytest"),
            ("Analytics Associate", "Insights", "Bengaluru / Hybrid",
             "Create reporting datasets and dashboards. Explain data quality checks and insights to the product team.", "SQL, Power BI, Excel, pandas"),
            ("Frontend Developer", "Experience", "Remote / India",
             "Build responsive interfaces and collaborate with designers on usable, accessible interactions.", "React, JavaScript, CSS"),
        ]
        roles = []
        for title, team, location, description, skills in specs:
            job, _ = Job.objects.get_or_create(owner=user, title=title, defaults={
                "team": team, "location": location, "description": description, "required_skills": skills,
            })
            roles.append(job)
        cases = [
            ("Rowan D.", 0, Applicant.Stage.INTERVIEW, "Built Django REST Framework endpoints for a library catalogue.\nWrote pytest tests for authentication and filtering.\nSkills: Django, Python, SQL"),
            ("Morgan K.", 0, Applicant.Stage.REVIEW, "Developed a FastAPI inventory demo and documented REST APIs.\nImplemented request validation and pagination in Python."),
            ("Taylor R.", 1, Applicant.Stage.NEW, "Designed Power BI dashboards for mock retail data.\nAnalyzed sales trends using SQL and pandas."),
            ("Jordan P.", 1, Applicant.Stage.CLOSED, "Created Excel summaries for a fictional volunteer programme.\nDocumented the steps for cleaning duplicate records."),
            ("Casey V.", 2, Applicant.Stage.NEW, "Implemented React components for a personal task tracker.\nTested keyboard navigation and form input across breakpoints."),
        ]
        for name, index, stage, resume in cases:
            Applicant.objects.get_or_create(job=roles[index], name=name, defaults={"stage": stage, "resume": resume})
        self.stdout.write(self.style.SUCCESS("Demo ready. Sign in as orbit-demo with OrbitDemo-2027! (new account only)."))
