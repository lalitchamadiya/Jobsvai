from django.urls import path
from . import views

app_name = "candidate_panel"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("jobs/<int:job_id>/apply/", views.apply, name="apply"),
    path("applications/<int:application_id>/withdraw/", views.withdraw_application, name="withdraw_application"),
    path("resumes/", views.resume_create, name="resume_create"),
    path("resumes/<int:resume_id>/primary/", views.resume_set_primary, name="resume_set_primary"),
    path("resumes/<int:resume_id>/delete/", views.resume_delete, name="resume_delete"),
]
