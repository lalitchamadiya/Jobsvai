from django.urls import path
from . import views

app_name = "employer_panel"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("company/", views.company_create, name="company_create"),
    path("jobs/", views.job_create, name="job_create"),
    path("jobs/<int:job_id>/status/", views.job_toggle_status, name="job_toggle_status"),
    path("applications/<int:application_id>/", views.update_application, name="update_application"),
]
