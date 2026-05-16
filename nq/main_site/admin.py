from django.contrib import admin
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import *

# Register your models here.

# admin.site.register(Doctor)
admin.site.register(Client)
admin.site.register(Office)
admin.site.register(Agent)
admin.site.register(Moderation)
admin.site.register(Occupation)

admin.site.register(ClientHeight)


class UserAdmin(BaseUserAdmin):
    form = UserChangeForm
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "username",
                    "password",
                )
            },
        ),
        (_("Personal info"), {"fields": ("first_name", "last_name")}),
        (
            _("Permissions"),
            {
                "fields": (
                    "role",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
        (_("user_info"), {"fields": ("mobile", "must_change_password")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("username", "password1", "password2", "mobile", "email"),
            },
        ),
    )
    list_display = ["username", "first_name", "last_name", "is_staff", "mobile"]
    search_fields = ("username", "first_name", "last_name")
    ordering = ("username",)


admin.site.register(User, UserAdmin)


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    readonly_fields = ["report_uid"]


@admin.register(TestsIssueReport)
class TestsIssueReportAdmin(admin.ModelAdmin):
    readonly_fields = ["issue_uid"]

@admin.register(TempFile)
class TempFileAdmin(admin.ModelAdmin):
    readonly_fields = ["key"]