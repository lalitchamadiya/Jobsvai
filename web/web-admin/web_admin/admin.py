from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Application, Company, Job, Package, Resume, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "is_verified", "is_staff", "date_joined")
    list_filter = ("role", "is_verified", "is_staff", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Jobsvai Profile", {"fields": ("role", "phone", "is_verified")}),
    )


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "currency", "duration_days", "job_post_limit", "is_active")
    list_filter = ("is_active", "currency")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "package", "location", "is_verified", "created_at")
    list_filter = ("is_verified", "company_size")
    search_fields = ("name", "location", "owner__username", "owner__email")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "work_mode", "employment_type", "status", "is_featured", "created_at")
    list_filter = ("status", "work_mode", "employment_type", "is_featured")
    search_fields = ("title", "company__name", "location")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("title", "candidate", "experience_years", "is_primary", "updated_at")
    list_filter = ("is_primary",)
    search_fields = ("title", "headline", "candidate__username", "candidate__email")


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("job", "candidate", "status", "applied_at")
    list_filter = ("status",)
    search_fields = ("job__title", "candidate__username", "candidate__email")

