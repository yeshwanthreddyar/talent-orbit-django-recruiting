from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from .forms import ApplicantForm, JobForm, StageForm
from .models import Applicant, Job
from .nlp import draft, evidence


@never_cache
def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your private workspace is ready.")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})


def _jobs(request):
    return Job.objects.filter(owner=request.user)


def _applicants(request):
    return Applicant.objects.filter(job__owner=request.user).select_related("job")


def _filtered(queryset, request, fields):
    query = request.GET.get("q", "").strip()[:120]
    if not query:
        return queryset, query
    condition = Q()
    for field in fields:
        condition |= Q(**{f"{field}__icontains": query})
    return queryset.filter(condition), query


def _form(request, title, form, cancel, eyebrow, description):
    return render(request, "workspace/form.html", locals())


@login_required
@never_cache
def dashboard(request):
    jobs = _jobs(request)
    applicants = _applicants(request)
    counts = {row["stage"]: row["total"] for row in applicants.order_by().values("stage").annotate(total=Count("id"))}
    columns = [(code, label, counts.get(code, 0)) for code, label in Applicant.Stage.choices]
    return render(request, "workspace/dashboard.html", {
        "open_roles": jobs.filter(open=True).count(),
        "applicant_count": applicants.count(),
        "interview_count": counts.get(Applicant.Stage.INTERVIEW, 0),
        "columns": columns, "recent_jobs": jobs[:4], "recent_applicants": applicants[:5],
    })


@login_required
@never_cache
def jobs(request):
    records, query = _filtered(_jobs(request).annotate(total_applicants=Count("applicants")), request, ("title", "team", "location"))
    return render(request, "workspace/jobs.html", {"records": records, "query": query})


@login_required
@never_cache
def job_create(request):
    form = JobForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        job = form.save(commit=False)
        job.owner = request.user
        job.save()
        messages.success(request, "Role created.")
        return redirect("job_detail", pk=job.pk)
    return _form(request, "Create a role", form, "jobs", "01 / Roles",
                 "Add the role details and the skills your team is looking for.")


@login_required
@never_cache
def job_detail(request, pk):
    job = get_object_or_404(_jobs(request), pk=pk)
    applicants = _applicants(request).filter(job=job)
    return render(request, "workspace/job.html", {"job": job, "applicants": applicants})


@login_required
@never_cache
def job_edit(request, pk):
    job = get_object_or_404(_jobs(request), pk=pk)
    form = JobForm(request.POST if request.method == "POST" else None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Role updated.")
        return redirect("job_detail", pk=job.pk)
    return _form(request, "Edit role", form, "jobs", "01 / Roles", job.title)


@login_required
@never_cache
def job_delete(request, pk):
    job = get_object_or_404(_jobs(request), pk=pk)
    if request.method == "POST":
        job.delete()
        messages.success(request, "Role and associated applicant records deleted.")
        return redirect("jobs")
    return render(request, "workspace/delete.html",
                  {"name": job.title, "cancel": "jobs", "note": "This also deletes the applicants attached to this role."})


@login_required
@never_cache
def applicants(request):
    records, query = _filtered(_applicants(request), request, ("name", "job__title"))
    stage = request.GET.get("stage", "")
    if stage in Applicant.Stage.values:
        records = records.filter(stage=stage)
    return render(request, "workspace/applicants.html", {
        "records": records, "query": query, "stage": stage, "stages": Applicant.Stage.choices,
    })


@login_required
@never_cache
def applicant_create(request, job_pk):
    job = get_object_or_404(_jobs(request), pk=job_pk)
    form = ApplicantForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        applicant = form.save(commit=False)
        applicant.job = job
        applicant.save()
        messages.success(request, "Applicant added to the New stage.")
        return redirect("applicant_detail", pk=applicant.pk)
    return _form(request, "Add an applicant", form, "applicants", "02 / Applicants", job.title)


@login_required
@never_cache
def applicant_detail(request, pk):
    applicant = get_object_or_404(_applicants(request), pk=pk)
    return render(request, "workspace/applicant.html", {
        "applicant": applicant, "stage_form": StageForm(instance=applicant),
        "evidence": evidence(applicant.resume),
    })


@login_required
@never_cache
def applicant_edit(request, pk):
    applicant = get_object_or_404(_applicants(request), pk=pk)
    form = ApplicantForm(request.POST if request.method == "POST" else None, instance=applicant)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Applicant record updated.")
        return redirect("applicant_detail", pk=applicant.pk)
    return _form(request, "Edit applicant", form, "applicants", "02 / Applicants", applicant.name)


@login_required
@never_cache
@require_POST
def stage_update(request, pk):
    applicant = get_object_or_404(_applicants(request), pk=pk)
    form = StageForm(request.POST, instance=applicant)
    if form.is_valid():
        form.save()
        messages.success(request, "Pipeline stage updated by you.")
    else:
        messages.error(request, "Choose a listed stage.")
    return redirect("applicant_detail", pk=applicant.pk)


@login_required
@never_cache
def applicant_delete(request, pk):
    applicant = get_object_or_404(_applicants(request), pk=pk)
    if request.method == "POST":
        applicant.delete()
        messages.success(request, "Applicant and stored resume text deleted.")
        return redirect("applicants")
    return render(request, "workspace/delete.html",
                  {"name": applicant.name, "cancel": "applicants", "note": "This permanently removes the stored resume text and notes."})


@login_required
@never_cache
def studio(request):
    jobs = _jobs(request)
    job = None
    output = mode = variant = None
    if request.method == "POST":
        try:
            job_id = int(request.POST.get("job", ""))
        except ValueError:
            job_id = None
        job = get_object_or_404(jobs, pk=job_id)
        variant = request.POST.get("variant", "")
        if variant in {"description", "questions"}:
            output, mode = draft(job, variant)
        else:
            messages.error(request, "Choose a supported draft type.")
    elif request.GET.get("job", "").isdigit() and len(request.GET["job"]) < 18:
        job = jobs.filter(pk=int(request.GET["job"])).first()
    return render(request, "workspace/studio.html",
                  {"jobs": jobs, "selected": job, "draft": output, "mode": mode, "variant": variant})
