from pydantic import BaseModel, EmailStr

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class SignupRequest(BaseModel):
    company_name: str
    owner_first_name: str
    owner_last_name: str
    email: EmailStr
    password: str

# SuperAdmin signup payload
class SuperAdminSignupRequest(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str

# Refresh token request body
class RefreshTokenRequest(BaseModel):
    refresh_token: str