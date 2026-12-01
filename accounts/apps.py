from django.apps import AppConfig
from django.db.models.signals import post_migrate

ROLE_GROUPS = ("Student", "Lecturer", "Admin")


def create_default_groups(sender, **kwargs):
    """Make sure the three RBAC groups exist after every migrate."""
    from django.contrib.auth.models import Group

    for name in ROLE_GROUPS:
        Group.objects.get_or_create(name=name)


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"

    def ready(self):
        post_migrate.connect(create_default_groups, sender=self)
