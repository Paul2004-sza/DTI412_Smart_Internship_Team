from django.contrib import admin, messages
from django.utils import timezone

from .models import InternshipRequest


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ("position", "company_name", "student", "status", "duration_weeks", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("company_name", "position", "student__username", "student__student_id")
    readonly_fields = ("created_at", "updated_at")
    actions = ["approve_selected", "reject_selected"]

    def _decide(self, request, queryset, status):
        count = queryset.update(status=status, reviewed_by=request.user, reviewed_at=timezone.now())
        self.message_user(request, f"{count} request(s) marked {status}.", messages.SUCCESS)

    @admin.action(description="Approve selected requests")
    def approve_selected(self, request, queryset):
        self._decide(request, queryset, "approved")

    @admin.action(description="Reject selected requests")
    def reject_selected(self, request, queryset):
        self._decide(request, queryset, "rejected")
