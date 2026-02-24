import jwt
from datetime import datetime, timedelta
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired


from accounts.models import User
#from core.signals import user_locked


class AuthService:

    JWT_ALGORITHM = "HS256"
    ACCESS_TOKEN_EXP = 15  # minutes
    REFRESH_TOKEN_EXP = 7  # days
    MAX_FAILED_ATTEMPTS = 5

    # ---------------- REGISTER ---------------- #

    @staticmethod
    def registerUser(email: str, password: str, role: str):

        if User.objects.filter(email=email).exists():
            raise ValidationError("Email already exists")

        user = User(
            email=email,
            role=role
        )
        user.set_password(password)
        user.save()

        AuthService._send_verification_email(user)

        return user

    # ---------------- AUTHENTICATE ---------------- #

    @staticmethod
    def authenticate(email: str, password: str):

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise ValidationError("Invalid credentials")

        if user.isLocked:
            raise ValidationError("Account locked")

        if not user.check_password(password):
            user.failedLoginAttempts += 1

            if user.failedLoginAttempts >= AuthService.MAX_FAILED_ATTEMPTS:
                user.isLocked = True
                user.save()
               
            user.save()
            raise ValidationError("Invalid credentials")

        # success login
        user.failedLoginAttempts = 0
        user.lastLogin = timezone.now()
        user.save()

        access_token = AuthService._generate_access_token(user)
        refresh_token = AuthService._generate_refresh_token(user)

        return {
            "access": access_token,
            "refresh": refresh_token,
            "user": user
        }

    # ---------------- EMAIL VERIFICATION ---------------- #

    @staticmethod
    def _send_verification_email(user: User):
        signer = TimestampSigner()
        token = signer.sign(user.email)

        # ici normalement envoi email async
        print(f"Verification token for {user.email}: {token}")

    @staticmethod
    def verifyEmail(token: str):

        signer = TimestampSigner()

        try:
            email = signer.unsign(token, max_age=60 * 60 * 24)  # 24h
        except SignatureExpired:
            raise ValidationError("Verification link expired")
        except BadSignature:
            raise ValidationError("Invalid verification token")

        user = User.objects.get(email=email)
        user.isEmailVerified = True
        user.save()

        return user

    @staticmethod
    def resendVerificationEmail(user: User):
        AuthService._send_verification_email(user)

    # ---------------- JWT ---------------- #

    @staticmethod
    def _generate_access_token(user: User):

        payload = {
            "user_id": str(user.id),
            "role": user.role,
            "type": "access",
            "exp": datetime.utcnow() + timedelta(minutes=AuthService.ACCESS_TOKEN_EXP),
            "iat": datetime.utcnow()
        }

        return jwt.encode(payload, settings.SECRET_KEY, algorithm=AuthService.JWT_ALGORITHM)

    @staticmethod
    def _generate_refresh_token(user: User):

        payload = {
            "user_id": str(user.id),
            "type": "refresh",
            "exp": datetime.utcnow() + timedelta(days=AuthService.REFRESH_TOKEN_EXP),
            "iat": datetime.utcnow()
        }

        return jwt.encode(payload, settings.SECRET_KEY, algorithm=AuthService.JWT_ALGORITHM)


   
    @staticmethod
    def refreshAccessToken(refresh_token: str):

        try:
            payload = jwt.decode(
                refresh_token,
                settings.SECRET_KEY,
                algorithms=[AuthService.JWT_ALGORITHM]
            )
        except jwt.ExpiredSignatureError:
            raise ValidationError("Refresh token expired")
        except jwt.InvalidTokenError:
            raise ValidationError("Invalid token")

        if payload.get("type") != "refresh":
            raise ValidationError("Invalid token type")

        user = User.objects.get(id=payload["user_id"])

        return AuthService._generate_access_token(user)

    # ---------------- PASSWORD RESET ---------------- #

    @staticmethod
    def generatePasswordResetToken(email: str):

        signer = TimestampSigner()
        token = signer.sign(email)
        return token

    @staticmethod
    def resetPassword(token: str, newPassword: str):

        signer = TimestampSigner()

        try:
            email = signer.unsign(token, max_age=3600)
        except SignatureExpired:
            raise ValidationError("Token expired")
        except BadSignature:
            raise ValidationError("Invalid token")

        user = User.objects.get(email=email)
        user.set_password(newPassword)
        user.save()

        return user

    @staticmethod
    def changePassword(user: User, oldPassword: str, newPassword: str):
    
      if not user.check_password(oldPassword):
        raise ValidationError("Old password is incorrect")
      user.set_password(newPassword)
      user.save()
      return user    

    # ---------------- ADMIN ACTIONS ---------------- #

    @staticmethod
    def deactivateUser(user: User):
        user.isActive = False
        user.save()

    @staticmethod
    def activateUser(user: User):
        user.isActive = True
        user.save()

    @staticmethod
    def unlockUser(user: User):
        user.isLocked = False
        user.failedLoginAttempts = 0
        user.save()