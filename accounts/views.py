from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from internships.models import InternshipRequest

from .decorators import role_required
from .forms import ProfileForm, RegisterForm

User = get_user_model()
ROLES = ("Student", "Lecturer", "Admin")


def _safe_next(request):
    url = request.POST.get("next") or request.GET.get("next")
    if url and url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()}):
        return url
    return None


# ---------------------------------------------------------------- auth ----
def user_login(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(_safe_next(request) or "dashboard")
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    for f in form.fields.values():
        f.widget.attrs["class"] = "input"
    form.fields["username"].widget.attrs.update({"autofocus": True, "placeholder": "Your username"})
    form.fields["password"].widget.attrs.update({"placeholder": "Your password"})
    return render(request, "accounts/login.html", {"form": form, "next": _safe_next(request) or ""})


@require_POST
def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login")


def register(request):
    """Challenge B: self-registration (always creates a Student)."""
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        group, _ = Group.objects.get_or_create(name="Student")
        user.groups.add(group)
        login(request, user)
        messages.success(request, f"Account created. Welcome, {user.first_name}!")
        return redirect("dashboard")
    return render(request, "accounts/register.html", {"form": form})


# ------------------------------------------------------------ profile ----
@login_required
def profile(request):
    """Challenge A."""
    return render(request, "accounts/profile.html", {"profile_user": request.user})


@login_required
def profile_edit(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")
    return render(request, "accounts/profile_edit.html", {"form": form})


# ---------------------------------------------------------- dashboards ----
@login_required
def dashboard(request):
    """Challenge C: content switches by role."""
    user = request.user
    role = user.role
    ctx = {"role": role}

    if role == "Admin":
        total = User.objects.count()
        lecturers = User.objects.filter(groups__name="Lecturer", is_superuser=False).distinct().count()
        admins = User.objects.filter(Q(is_superuser=True) | Q(groups__name="Admin")).distinct().count()
        ctx.update(
            user_stats={"total": total, "lecturers": lecturers, "admins": admins,
                        "students": max(total - lecturers - admins, 0)},
            stats=InternshipRequest.objects.summary(),
            recent_users=User.objects.order_by("-date_joined")[:5],
            recent_requests=InternshipRequest.objects.select_related("student")[:4],
        )
    elif role == "Lecturer":
        queue = InternshipRequest.objects.select_related("student").filter(status="pending").order_by("created_at")
        ctx.update(stats=InternshipRequest.objects.summary(), queue=queue[:5])
    else:
        mine = InternshipRequest.objects.filter(student=user)
        ctx.update(stats=mine.summary(), my_requests=mine[:4])
    return render(request, "accounts/dashboard.html", ctx)


@role_required("Lecturer")
def lecturer_dashboard(request):
    """Part 5: 403 for anyone who is not a Lecturer / Admin."""
    queue = InternshipRequest.objects.select_related("student").filter(status="pending").order_by("created_at")
    recent = InternshipRequest.objects.select_related("student", "reviewed_by").exclude(status="pending").order_by("-reviewed_at")[:6]
    return render(request, "accounts/lecturer_dashboard.html",
                  {"queue": queue, "recent": recent, "stats": InternshipRequest.objects.summary()})


# --------------------------------------------------- admin: user roles ----
@role_required("Admin")
def manage_users(request):
    users = User.objects.prefetch_related("groups").order_by("username")
    return render(request, "accounts/manage_users.html", {"users": users, "roles": ROLES})


@role_required("Admin")
@require_POST
def change_role(request, pk):
    target = get_object_or_404(User, pk=pk)
    role = request.POST.get("role")
    if role not in ROLES:
        messages.error(request, "Unknown role.")
    elif target == request.user:
        messages.warning(request, "You cannot change your own role.")
    elif target.is_superuser:
        messages.warning(request, "Superuser roles are managed from /admin/.")
    else:
        target.groups.set([Group.objects.get_or_create(name=role)[0]])
        target.is_staff = role == "Admin"
        target.save(update_fields=["is_staff"])
        messages.success(request, f"{target.username} is now a {role}.")
    return redirect("manage_users")
