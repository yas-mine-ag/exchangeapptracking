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

@router.post("/change-password")
def change_password(request, old_password: str, new_password: str):
    """
    Change the password of the currently authenticated user
    """
    user = request.user  # assumes you have authentication middleware setting request.user
    try:
        AuthService.changePassword(user, old_password, new_password)
        return {"message": "Password changed successfully"}
    except ValidationError as e:
        return {"error": str(e)}    

#NEED TO ADD TOKEN MANIP IN FRONT
@router.post("/logout")
def logout(request, refresh_token: str):
    """
    Logout the user by marking their refresh token as invalid in memory/session
    """
    try:
        AuthService.logout(refresh_token)
        return {"message": "Successfully logged out"}
    except ValidationError as e:
        return {"error": str(e)}