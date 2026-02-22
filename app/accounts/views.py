from ninja import Router
from django.contrib.auth import authenticate
from .schemas import RegisterIn, LoginIn, TokenOut
import jwt
from django.conf import settings
from datetime import datetime, timedelta
from .models import User

router = Router()

@router.post("/register", response={201: dict, 400: dict})
def register(request, data: RegisterIn):
    if User.objects.filter(username=data.username).exists():
        return 400, {"message": "Username already taken. Please choose another."}
    
    try:
        user = User.objects.create_user(
            username=data.username,
            password=data.password,
            role=data.role
        )
        return 201, {"id": str(user.id), "message": "User created successfully"}
    except Exception as e:
       
        return 400, {"message": str(e)}


@router.post("/login", response={200: TokenOut, 401: dict, 400: dict})
def login(request, data: LoginIn):
    user = authenticate(username=data.username, password=data.password)
    if not user:
        return 401, {"message": "Invalid credentials"}
    
    token = jwt.encode({
        "user_id": str(user.id),
        "exp": datetime.utcnow() + timedelta(days=1)
    }, settings.SECRET_KEY, algorithm="HS256")
    
    return 200, {"token": token, "username": user.username}