from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AuthRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr


class OTPVerifyRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    otp: str = Field(pattern=r"^\d{6}$")


class GoogleAuthRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id_token: str = Field(min_length=20)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None = None
    is_email_verified: bool
    auth_provider: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse
