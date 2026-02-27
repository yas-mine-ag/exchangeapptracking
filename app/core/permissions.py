from __future__ import annotations

from functools import wraps
from typing import Callable

from django.http import HttpRequest

from core.enums import UserRole

from core.permissions import PermissionDenied, ResourceNotOwned, PartnerLinkRequired

__all__ = ["PermissionDenied", "ResourceNotOwned", "PartnerLinkRequired"]
# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------

class PermissionDenied(Exception):
    """Raised when a user attempts an action their role does not allow."""

class ResourceNotOwned(Exception):
    """Raised when a user attempts to mutate a resource they do not own."""

class PartnerLinkRequired(Exception):
    """Raised when no active PartnerLink exists between a transitaire and importateur."""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_user(request: HttpRequest):
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        raise PermissionDenied("Authentication required.")
    return user


# ---------------------------------------------------------------------------
# Decorators
# ---------------------------------------------------------------------------

def require_role(*roles: UserRole) -> Callable:
    """
    Allow access only to users whose role is in the given list.

    Usage:
        @require_role(UserRole.ADMIN)
        @require_role(UserRole.TRANSITAIRE, UserRole.ADMIN)
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(request: HttpRequest, *args, **kwargs):
            user = _get_user(request)
            if user.role not in roles:
                raise PermissionDenied(
                    f"Role '{user.role}' is not allowed. Required: {[r.value for r in roles]}"
                )
            return func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_active_account(func: Callable) -> Callable:
    """
    Ensure the user's account is active (is_active) and email-verified (isEmailVerified).

    Works as a plain decorator or as auth= in Django Ninja.
    """
    @wraps(func)
    def wrapper(request: HttpRequest, *args, **kwargs):
        user = _get_user(request)
        if not user.is_active:
            raise PermissionDenied("Account is deactivated.")
        if not user.isEmailVerified:
            raise PermissionDenied("Email address is not verified.")
        return func(request, *args, **kwargs)
    return wrapper


def require_own_resource(model, pk_kwarg: str = "pk") -> Callable:
    """
    Ensure the resource identified by `pk_kwarg` belongs to the requesting user.
    Bypassed automatically for ADMIN users.

    Usage:
        @require_own_resource(Job, pk_kwarg="job_id")
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(request: HttpRequest, *args, **kwargs):
            user = _get_user(request)

            if user.role == UserRole.ADMIN:
                return func(request, *args, **kwargs)

            pk = kwargs.get(pk_kwarg)
            if pk is None:
                raise ResourceNotOwned("Resource identifier missing.")

            try:
                obj = model.objects.get(pk=pk)
            except model.DoesNotExist:
                raise PermissionDenied("Resource not found.")

            owner_id = getattr(obj, "userId_id", None) or getattr(obj, "user_id", None)
            if str(owner_id) != str(user.pk):
                raise ResourceNotOwned("You do not own this resource.")

            return func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_partner_link(transitaire_field: str, importateur_field: str) -> Callable:
    """
    Verify that an active PartnerLink exists between the transitaire and importateur
    referenced in the request kwargs.

    Usage:
        @require_partner_link("transitaire_id", "importateur_id")
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(request: HttpRequest, *args, **kwargs):
            user = _get_user(request)

            if user.role == UserRole.ADMIN:
                return func(request, *args, **kwargs)

            transitaire_id = kwargs.get(transitaire_field)
            importateur_id = kwargs.get(importateur_field)

            if not transitaire_id or not importateur_id:
                raise PartnerLinkRequired("Transitaire and importateur IDs are required.")

            from partners.models import PartnerLink  # local import — no cross-app import at module level

            link_exists = PartnerLink.objects.filter(
                transitaireId=transitaire_id,
                importateurId=importateur_id,
                isActive=True,
            ).exists()

            if not link_exists:
                raise PartnerLinkRequired(
                    "No active partnership exists between this transitaire and importateur."
                )

            return func(request, *args, **kwargs)
        return wrapper
    return decorator