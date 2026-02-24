from ninja import Router
from django.core.exceptions import ValidationError
from .services import AuthService

router = Router()


@router.post("/register")
def register(request, email: str, password: str, role: str):
    try:
        user = AuthService.registerUser(email, password, role)
        return {"message": "User created. Verify email."}
    except ValidationError as e:
        return {"error": str(e)}


@router.post("/login")
def login(request, email: str, password: str):
    try:
        result = AuthService.authenticate(email, password)
        return {
            "access": result["access"],
            "refresh": result["refresh"],
        }
    except ValidationError as e:
        return {"error": str(e)}


@router.post("/verify-email")
def verify_email(request, token: str):
    AuthService.verifyEmail(token)
    return {"message": "Email verified"}


@router.post("/refresh")
def refresh_token(request, refresh_token: str):
    access = AuthService.refreshAccessToken(refresh_token)
    return {"access": access}