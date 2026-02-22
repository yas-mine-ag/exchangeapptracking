from ninja import Schema
from uuid import UUID

class RegisterIn(Schema):
    username: str
    password: str
    role: str

class LoginIn(Schema):
    username: str
    password: str

class TokenOut(Schema):
    token: str
    username: str