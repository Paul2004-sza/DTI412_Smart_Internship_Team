from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from accounts.decorators import role_required

from .forms import InternshipRequestForm
from .models import InternshipRequest

STAFF_ROLES = ("Lecturer", "Admin")


def _visible(user):
    """Students see only their own requests; Lecturers/Admins see everything."""
    qs = InternshipRequest.objects.select_related("student", "reviewed_by")
    return qs if user.role in STAFF_ROLES else qs.filter(student=user)


def _owned_or_admin(request, pk):
    obj = get_object_or_404(InternshipRequest, pk=pk)
    if obj.student_id != request.user.id and request.user.role != "Admin":
        raise PermissionDenied
    return obj


@login_required
def request_list(request):
    qs = _visible(request.user)
    stats = qs.summary()
    status = request.GET.get("status", "")
    if status in dict(InternshipRequest.STATUS_CHOICES):
        qs = qs.filter(status=status)
    return render(request, "internships/list.html",
                  {"requests": qs, "stats": stats, "active_status": status,
                   "is_staff_view": request.user.role in STAFF_ROLES})


@role_required("Student")
def request_create(request):
    form = InternshipRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.student = request.user
        obj.save()
        messages.success(request, "Request submitted. A lecturer will review it soon.")
        return redirect(obj)
    return render(request, "internships/form.html", {"form": form, "mode": "create"})


@login_required
def request_detail(request, pk):
    obj = get_object_or_404(InternshipRequest.objects.select_related("student", "reviewed_by"), pk=pk)
    if request.user.role not in STAFF_ROLES and obj.student_id != request.user.id:
        raise PermissionDenied
    can_edit = obj.is_pending and (obj.student_id == request.user.id or request.user.role == "Admin")
    return render(request, "internships/detail.html",
                  {"req": obj, "can_edit": can_edit, "can_review": request.user.role in STAFF_ROLES})


@login_required
def request_edit(request, pk):
    obj = _owned_or_admin(request, pk)
    if not obj.is_pending:
        messages.warning(request, "Only pending requests can be edited.")
        return redirect(obj)
    form = InternshipRequestForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Request updated.")
        return redirect(obj)
    return render(request, "internships/form.html", {"form": form, "mode": "edit", "req": obj})


@login_required
@require_POST
def request_delete(request, pk):
    obj = _owned_or_admin(request, pk)
    if not obj.is_pending and request.user.role != "Admin":
        messages.warning(request, "Only pending requests can be withdrawn.")
        return redirect(obj)
    obj.delete()
    messages.info(request, "Request withdrawn.")
    return redirect("request_list")


@role_required("Lecturer")
@require_POST
def request_review(request, pk):
    obj = get_object_or_404(InternshipRequest, pk=pk)
    decision = request.POST.get("decision")
    if decision not in dict(InternshipRequest.STATUS_CHOICES):
        return HttpResponseBadRequest("Invalid decision.")
    obj.status = decision
    obj.reviewer_comment = request.POST.get("comment", "").strip()
    obj.reviewed_by = None if decision == "pending" else request.user
    obj.reviewed_at = None if decision == "pending" else timezone.now()
    obj.save()
    verb = {"approved": "approved", "rejected": "rejected", "pending": "reopened"}[decision]
    messages.success(request, f"{obj.student.display_name}'s request was {verb}.")
    nxt = request.POST.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(obj)
