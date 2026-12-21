from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from web_admin.models import Application, Company, Job, User


def unique_slug(model, value):
    base = slugify(value) or "item"
    slug, n = base, 2
    while model.objects.filter(slug=slug).exists():
        slug = f"{base}-{n}"
        n += 1
    return slug


def _clean_optional_url(raw_url):
    url = (raw_url or "").strip()
    if not url:
        return ""
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"
    URLValidator()(url)
    return url


def _parse_optional_int(raw_value):
    value = (raw_value or "").strip()
    if not value:
        return None
    parsed = int(value)
    if parsed < 0:
        raise ValueError("Salary must be non-negative.")
    return parsed


@login_required
def overview(request):
    if request.user.role != User.Role.EMPLOYER:
        messages.info(request, "The employer dashboard is only available for employer accounts.")
        return redirect("public_website:home")

    company = Company.objects.filter(owner=request.user).select_related("package").first()
    applications_qs = Application.objects.select_related("candidate", "resume").order_by("-applied_at")
    jobs = (
        Job.objects.filter(company__owner=request.user)
        .select_related("company")
        .prefetch_related(Prefetch("applications", queryset=applications_qs))
        .order_by("-created_at")
    )

    stats = {
        "total_jobs": jobs.count(),
        "published_jobs": jobs.filter(status=Job.Status.PUBLISHED).count(),
        "total_applicants": Application.objects.filter(job__company__owner=request.user).count(),
        "shortlisted": Application.objects.filter(
            job__company__owner=request.user,
            status__in=(Application.Status.SHORTLISTED, Application.Status.INTERVIEW, Application.Status.OFFERED),
        ).count(),
    }

    return render(
        request,
        "employer_panel/overview.html",
        {
            "company": company,
            "jobs": jobs,
            "stats": stats,
            "company_sizes": Company.Size.choices,
            "work_mode_choices": Job.WorkMode.choices,
            "employment_type_choices": Job.EmploymentType.choices,
            "experience_level_choices": Job.ExperienceLevel.choices,
            "review_statuses": [
                (value, label)
                for value, label in Application.Status.choices
                if value not in (Application.Status.SUBMITTED, Application.Status.WITHDRAWN)
            ],
        },
    )


@login_required
@require_POST
def company_create(request):
    if request.user.role != User.Role.EMPLOYER:
        return redirect("public_website:home")

    name = request.POST.get("name", "").strip()
    if not name:
        messages.error(request, "Enter your company name.")
        return redirect("employer_panel:overview")

    try:
        website = _clean_optional_url(request.POST.get("website", ""))
    except ValidationError:
        messages.error(request, "Enter a valid website URL (for example, https://company.com).")
        return redirect("employer_panel:overview")

    company_size = request.POST.get("company_size", "").strip()
    if company_size not in Company.Size.values:
        company_size = ""

    existing = Company.objects.filter(owner=request.user).first()
    if existing:
        existing.name = name
        existing.location = request.POST.get("location", "").strip()
        existing.website = website
        existing.industry = request.POST.get("industry", "").strip()
        existing.company_size = company_size
        existing.description = request.POST.get("description", "").strip()
        existing.save(
            update_fields=["name", "location", "website", "industry", "company_size", "description", "updated_at"]
        )
        messages.success(request, "Company profile updated.")
    else:
        Company.objects.create(
            owner=request.user,
            name=name,
            slug=unique_slug(Company, name),
            location=request.POST.get("location", "").strip(),
            website=website,
            industry=request.POST.get("industry", "").strip(),
            company_size=company_size,
            description=request.POST.get("description", "").strip(),
        )
        messages.success(request, "Company profile saved. It will be visible after verification.")
    return redirect("employer_panel:overview")


@login_required
@require_POST
def job_create(request):
    if request.user.role != User.Role.EMPLOYER:
        return redirect("public_website:home")

    company = get_object_or_404(Company, owner=request.user)
    if not company.is_verified:
        messages.error(request, "Your company must be verified before posting jobs.")
        return redirect("employer_panel:overview")

    title = request.POST.get("title", "").strip()
    description = request.POST.get("description", "").strip()
    location = request.POST.get("location", "").strip() or company.location
    if not title or not description or not location:
        messages.error(request, "Job title, location, and description are required.")
        return redirect("employer_panel:overview")

    work_mode = request.POST.get("work_mode", Job.WorkMode.ONSITE)
    if work_mode not in Job.WorkMode.values:
        work_mode = Job.WorkMode.ONSITE

    employment_type = request.POST.get("employment_type", Job.EmploymentType.FULL_TIME)
    if employment_type not in Job.EmploymentType.values:
        employment_type = Job.EmploymentType.FULL_TIME

    experience_level = request.POST.get("experience_level", Job.ExperienceLevel.MID)
    if experience_level not in Job.ExperienceLevel.values:
        experience_level = Job.ExperienceLevel.MID

    try:
        salary_min = _parse_optional_int(request.POST.get("salary_min"))
        salary_max = _parse_optional_int(request.POST.get("salary_max"))
    except ValueError:
        messages.error(request, "Salary values must be whole positive numbers.")
        return redirect("employer_panel:overview")

    if salary_min is not None and salary_max is not None and salary_min > salary_max:
        messages.error(request, "Minimum salary cannot exceed maximum salary.")
        return redirect("employer_panel:overview")

    currency = (request.POST.get("currency", "USD") or "USD").strip().upper()[:3]

    Job.objects.create(
        company=company,
        posted_by=request.user,
        title=title,
        slug=unique_slug(Job, title),
        location=location,
        work_mode=work_mode,
        employment_type=employment_type,
        experience_level=experience_level,
        salary_min=salary_min,
        salary_max=salary_max,
        currency=currency,
        description=description,
        requirements=request.POST.get("requirements", "").strip(),
        status=Job.Status.DRAFT,
    )
    messages.success(request, "Job saved as a draft. An administrator can publish it after review.")
    return redirect("employer_panel:overview")


@login_required
@require_POST
def job_toggle_status(request, job_id):
    if request.user.role != User.Role.EMPLOYER:
        return redirect("public_website:home")

    job = get_object_or_404(Job, pk=job_id, company__owner=request.user)
    action = request.POST.get("action")
    if action == "close" and job.status == Job.Status.PUBLISHED:
        job.status = Job.Status.CLOSED
        job.save(update_fields=["status", "updated_at"])
        messages.success(request, f'"{job.title}" has been closed.')
    elif action == "reopen" and job.status == Job.Status.CLOSED and job.company.is_verified:
        job.status = Job.Status.PUBLISHED
        job.save(update_fields=["status", "updated_at"])
        messages.success(request, f'"{job.title}" is now published again.')
    else:
        messages.info(request, "No status change was applied.")
    return redirect("employer_panel:overview")


@login_required
@require_POST
def update_application(request, application_id):
    if request.user.role != User.Role.EMPLOYER:
        return redirect("public_website:home")

    application = get_object_or_404(Application, pk=application_id, job__company__owner=request.user)
    if application.status == Application.Status.WITHDRAWN:
        messages.error(request, "Withdrawn applications cannot be updated.")
        return redirect("employer_panel:overview")

    valid = {value for value, _ in Application.Status.choices}
    status = request.POST.get("status")
    if status in valid and status not in (Application.Status.WITHDRAWN, Application.Status.SUBMITTED):
        application.status = status
        application.save(update_fields=["status", "updated_at"])
        messages.success(request, "Application status updated.")
    else:
        messages.error(request, "Choose a valid review status.")
    return redirect("employer_panel:overview")
