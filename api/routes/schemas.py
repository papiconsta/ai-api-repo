from pydantic import BaseModel, EmailStr, Field

pattern=r"^[A-Za-z0-9_.-]+$"


class UserSignUpRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50,pattern=pattern ,description="The username of the user")
    password: str = Field(min_length=8, max_length=100, description="The password of the user")
    email: EmailStr = Field(description="The email of the user")

class UserSignUpResponse(BaseModel):
    id: int = Field(..., description="The unique identifier of the user")
    username: str = Field(..., description="The username of the user")
    email: str = Field(..., description="The email of the user")

class TokenResponse(BaseModel):
    access_token: str = Field (..., description="the token back to the user") 
    token_type: str = Field("bearer",description="default value for bearer")
    