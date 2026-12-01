from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="dashboard", permanent=False)),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("register/", views.register, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("lecturer/", views.lecturer_dashboard, name="lecturer_dashboard"),
    path("manage/users/", views.manage_users, name="manage_users"),
    path("manage/users/<int:pk>/role/", views.change_role, name="change_role"),
]
