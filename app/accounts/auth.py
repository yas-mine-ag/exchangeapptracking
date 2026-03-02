import jwt
from django.conf import settings
from ninja.security import HttpBearer

from .models import User


class JWTAuth(HttpBearer):
    def authenticate(self, request, token: str):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            return None

        if payload.get("type") != "access":
            return None

        try:
            user = User.objects.get(pk=payload["user_id"])
        except User.DoesNotExist:
            return None

        if not user.is_active or user.isLocked:
            return None

        request.user = user
        return user