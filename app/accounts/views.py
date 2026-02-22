from ninja import Router
from django.contrib.auth import authenticate
from .schemas import RegisterIn, LoginIn, TokenOut
import jwt
from django.conf import settings
from datetime import datetime, timedelta
from .models import User

router = Router()

@router.post("/register")
def register(request, data: RegisterIn):
    user = User.objects.create_user(
        username=data.username, 
        password=data.password, 
        role=data.role
    )
    return {"id": str(user.id), "message": "Success"}

@router.post("/login", response=TokenOut)
def login(request, data: LoginIn):
    user = authenticate(username=data.username, password=data.password)
    if not user:
        return 401, {"message": "Invalid"}
    
    token = jwt.encode({
        "user_id": str(user.id),
        "exp": datetime.utcnow() + timedelta(days=1)
    }, settings.SECRET_KEY, algorithm="HS256")
    
    return {"token": token, "username": user.username}