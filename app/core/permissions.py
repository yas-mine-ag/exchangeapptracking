from functools import wraps
from django.core.exceptions import PermissionDenied

def role_required(allowed_roles):
    """
    ACL Decorator to restrict access based on core Enums.
    Usage: @role_required([UserRole.ADMIN, UserRole.TRANSITAIRE])
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            # Assumes user model has a 'role' field
            if request.user.is_authenticated and request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied
        return _wrapped_view
    return decorator