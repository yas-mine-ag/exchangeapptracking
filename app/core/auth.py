from ninja.security import HttpBearer
from django.conf import settings
import jwt
from accounts.models import User


class JWTAuth(HttpBearer):
    def authenticate(self, request, token: str):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user = User.objects.get(pk=payload["user_id"])
            request.user = user  # populate request.user pour les decorators
            return user
        except (jwt.ExpiredSignatureError, jwt.DecodeError, User.DoesNotExist):
            return None