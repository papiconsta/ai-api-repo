from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100, description="The username of the user")
    password: str = Field(min_length=8, max_length=100, description="The password of the user")

class UserSignUpRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100, description="The username of the user")
    password: str = Field(min_length=8, max_length=100, description="The password of the user")
    email: EmailStr = Field(description="The email of the user")

class UserSignUpResponse(BaseModel):
    id: int = Field(..., description="The unique identifier of the user")
    username: str = Field(..., description="The username of the user")
    email: str = Field(..., description="The email of the user")
    