from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """Allow only the given roles (Admins always pass). Anonymous -> login, wrong role -> 403."""

    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if request.user.role == "Admin" or request.user.role in roles:
                return view(request, *args, **kwargs)
            raise PermissionDenied

        return login_required(wrapped)

    return decorator
