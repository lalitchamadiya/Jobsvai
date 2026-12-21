from django.urls import path
from . import views

app_name = "web_admin"

urlpatterns = [
    path("health", views.health_check, name="health"),
    path("health/", views.health_check, name="health_slash"),
]
