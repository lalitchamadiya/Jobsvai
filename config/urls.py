from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from web_admin import views as account_views

urlpatterns = [
    path("accounts/login/", account_views.RoleLoginView.as_view(), name="login"),
    path("accounts/logout/", account_views.logout_view, name="logout"),
    path("accounts/register/", account_views.register, name="register"),
    path("admin/", admin.site.urls),
    path("api/", include("web_admin.urls")),
    path("candidate/", include("candidate_panel.urls")),
    path("employer/", include("employer_panel.urls")),
    path("", include("public_website.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

