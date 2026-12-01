from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "student_id", "faculty", "role_label", "is_staff")
    list_filter = ("is_staff", "is_superuser", "groups", "faculty")
    search_fields = ("username", "email", "student_id", "first_name", "last_name")
    fieldsets = UserAdmin.fieldsets + (("Campus information", {"fields": ("student_id", "faculty")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Campus information", {"fields": ("email", "student_id", "faculty")}),
    )

    @admin.display(description="Role")
    def role_label(self, obj):
        return obj.role
