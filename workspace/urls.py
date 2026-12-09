from django.urls import path
from . import views
urlpatterns = [
    path("register/", views.register, name="register"),
    path("", views.dashboard, name="dashboard"),
    path("roles/", views.jobs, name="jobs"),
    path("roles/new/", views.job_create, name="job_create"),
    path("roles/<int:pk>/", views.job_detail, name="job_detail"),
    path("roles/<int:pk>/edit/", views.job_edit, name="job_edit"),
    path("roles/<int:pk>/delete/", views.job_delete, name="job_delete"),
    path("roles/<int:job_pk>/applicants/new/", views.applicant_create, name="applicant_create"),
    path("applicants/", views.applicants, name="applicants"),
    path("applicants/<int:pk>/", views.applicant_detail, name="applicant_detail"),
    path("applicants/<int:pk>/edit/", views.applicant_edit, name="applicant_edit"),
    path("applicants/<int:pk>/delete/", views.applicant_delete, name="applicant_delete"),
    path("applicants/<int:pk>/stage/", views.stage_update, name="stage_update"),
    path("studio/", views.studio, name="studio"),
]
