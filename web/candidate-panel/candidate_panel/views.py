import os
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from web_admin.models import Application, Job, Resume, User

ALLOWED_RESUME_EXTENSIONS = {".pdf", ".doc", ".docx"}
MAX_RESUME_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


@login_required
def overview(request):
    if request.user.role != User.Role.CANDIDATE:
        messages.info(request, "The candidate dashboard is only available for candidate accounts.")
        return redirect("public_website:home")

    applications = (
        Application.objects.filter(candidate=request.user)
        .select_related("job", "job__company", "resume")
        .order_by("-applied_at")
    )
    resumes = Resume.objects.filter(candidate=request.user).order_by("-is_primary", "-updated_at")

    stats = {
        "total": applications.count(),
        "active": applications.filter(
            status__in=(
                Application.Status.SUBMITTED,
                Application.Status.REVIEWING,
                Application.Status.SHORTLISTED,
                Application.Status.INTERVIEW,
            )
        ).count(),
        "offered": applications.filter(status=Application.Status.OFFERED).count(),
        "resumes": resumes.count(),
    }

    return render(
        request,
        "candidate_panel/overview.html",
        {
            "applications": applications,
            "resumes": resumes,
            "stats": stats,
        },
    )


@login_required
@require_POST
def apply(request, job_id):
    if request.user.role != User.Role.CANDIDATE:
        messages.error(request, "Only candidate accounts can apply for jobs.")
        return redirect("public_website:home")

    job = get_object_or_404(Job, pk=job_id, status=Job.Status.PUBLISHED, company__is_verified=True)
    if Application.objects.filter(job=job, candidate=request.user).exists():
        messages.info(request, "You have already applied for this job.")
    else:
        resume_id = request.POST.get("resume_id")
        resume = None
        if resume_id:
            resume = Resume.objects.filter(pk=resume_id, candidate=request.user).first()
        if resume is None:
            resume = Resume.objects.filter(candidate=request.user, is_primary=True).first()
        Application.objects.create(
            job=job,
            candidate=request.user,
            resume=resume,
            cover_letter=request.POST.get("cover_letter", "").strip(),
        )
        messages.success(request, f"Your application for {job.title} was submitted.")
    return redirect("candidate_panel:overview")


@login_required
@require_POST
def withdraw_application(request, application_id):
    if request.user.role != User.Role.CANDIDATE:
        return redirect("public_website:home")

    application = get_object_or_404(Application, pk=application_id, candidate=request.user)
    if application.status in (Application.Status.WITHDRAWN, Application.Status.REJECTED):
        messages.info(request, "This application can no longer be withdrawn.")
    else:
        application.status = Application.Status.WITHDRAWN
        application.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Application for {application.job.title} withdrawn.")
    return redirect("candidate_panel:overview")


@login_required
@require_POST
def resume_create(request):
    if request.user.role != User.Role.CANDIDATE:
        return redirect("public_website:home")

    title = request.POST.get("title", "").strip()
    if not title:
        messages.error(request, "Please enter a resume title.")
        return redirect("candidate_panel:overview")

    headline = request.POST.get("headline", "").strip()
    summary = request.POST.get("summary", "").strip()
    raw_skills = request.POST.get("skills", "")
    skills = [s.strip() for s in raw_skills.split(",") if s.strip()][:25]

    raw_years = request.POST.get("experience_years", "0").strip() or "0"
    try:
        experience_years = Decimal(raw_years)
        if experience_years < 0 or experience_years > 60:
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        messages.error(request, "Enter a valid number of years of experience (0–60).")
        return redirect("candidate_panel:overview")

    uploaded = request.FILES.get("file")
    if uploaded:
        ext = os.path.splitext(uploaded.name)[1].lower()
        if ext not in ALLOWED_RESUME_EXTENSIONS:
            messages.error(request, "Resume file must be a PDF, DOC, or DOCX.")
            return redirect("candidate_panel:overview")
        if uploaded.size > MAX_RESUME_SIZE_BYTES:
            messages.error(request, "Resume file must be 5 MB or smaller.")
            return redirect("candidate_panel:overview")

    is_primary = bool(request.POST.get("is_primary")) or not Resume.objects.filter(candidate=request.user).exists()
    if is_primary:
        Resume.objects.filter(candidate=request.user, is_primary=True).update(is_primary=False)

    Resume.objects.create(
        candidate=request.user,
        title=title,
        headline=headline,
        summary=summary,
        skills=skills,
        experience_years=experience_years,
        file=uploaded or "",
        is_primary=is_primary,
    )
    messages.success(request, "Resume saved.")
    return redirect("candidate_panel:overview")


@login_required
@require_POST
def resume_set_primary(request, resume_id):
    if request.user.role != User.Role.CANDIDATE:
        return redirect("public_website:home")

    resume = get_object_or_404(Resume, pk=resume_id, candidate=request.user)
    Resume.objects.filter(candidate=request.user, is_primary=True).update(is_primary=False)
    resume.is_primary = True
    resume.save(update_fields=["is_primary", "updated_at"])
    messages.success(request, f'"{resume.title}" is now your primary resume.')
    return redirect("candidate_panel:overview")


@login_required
@require_POST
def resume_delete(request, resume_id):
    if request.user.role != User.Role.CANDIDATE:
        return redirect("public_website:home")

    resume = get_object_or_404(Resume, pk=resume_id, candidate=request.user)
    was_primary = resume.is_primary
    if resume.file:
        resume.file.delete(save=False)
    resume.delete()
    if was_primary:
        next_resume = Resume.objects.filter(candidate=request.user).first()
        if next_resume:
            next_resume.is_primary = True
            next_resume.save(update_fields=["is_primary", "updated_at"])
    messages.success(request, "Resume deleted.")
    return redirect("candidate_panel:overview")
