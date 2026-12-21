from django.urls import path
from . import views

app_name = "public_website"

urlpatterns = [
    path("", views.home, name="home"),
    path("jobs/<slug:slug>/", views.job_detail, name="job_detail"),
]
