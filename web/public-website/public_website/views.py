from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from web_admin.models import Application, Job, User


def home(request):
    jobs = (
        Job.objects.filter(status=Job.Status.PUBLISHED, company__is_verified=True)
        .select_related("company")
        .order_by("-is_featured", "-created_at")
    )

    query = request.GET.get("q", "").strip()
    location = request.GET.get("location", "").strip()
    work_mode = request.GET.get("work_mode", "").strip()
    employment_type = request.GET.get("employment_type", "").strip()

    if query:
        jobs = jobs.filter(
            Q(title__icontains=query)
            | Q(company__name__icontains=query)
            | Q(description__icontains=query)
            | Q(requirements__icontains=query)
        )
    if location:
        jobs = jobs.filter(location__icontains=location)
    if work_mode in Job.WorkMode.values:
        jobs = jobs.filter(work_mode=work_mode)
    else:
        work_mode = ""
    if employment_type in Job.EmploymentType.values:
        jobs = jobs.filter(employment_type=employment_type)
    else:
        employment_type = ""

    paginator = Paginator(jobs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    applied_job_ids = set()
    if request.user.is_authenticated and request.user.role == User.Role.CANDIDATE:
        applied_job_ids = set(
            Application.objects.filter(
                candidate=request.user,
                job_id__in=[job.id for job in page_obj.object_list],
            ).values_list("job_id", flat=True)
        )

    has_filters = bool(query or location or work_mode or employment_type)

    return render(
        request,
        "public_website/home.html",
        {
            "jobs": page_obj.object_list,
            "page_obj": page_obj,
            "total_jobs": paginator.count,
            "query": query,
            "location_query": location,
            "work_mode": work_mode,
            "employment_type": employment_type,
            "work_mode_choices": Job.WorkMode.choices,
            "employment_type_choices": Job.EmploymentType.choices,
            "applied_job_ids": applied_job_ids,
            "has_filters": has_filters,
        },
    )


def job_detail(request, slug):
    job = get_object_or_404(Job.objects.select_related("company"), slug=slug)
    is_public = job.status == Job.Status.PUBLISHED and job.company.is_verified
    is_owner = request.user.is_authenticated and job.company.owner_id == request.user.id
    is_staff = request.user.is_authenticated and request.user.is_staff
    if not (is_public or is_owner or is_staff):
        raise Http404("Job not found")

    existing_application = None
    if request.user.is_authenticated and request.user.role == User.Role.CANDIDATE:
        existing_application = Application.objects.filter(job=job, candidate=request.user).select_related("resume").first()

    return render(
        request,
        "public_website/job_detail.html",
        {
            "job": job,
            "is_public": is_public,
            "is_owner": is_owner,
            "existing_application": existing_application,
        },
    )
