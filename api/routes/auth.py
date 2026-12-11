from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

class LoginRequest(BaseModel):
    username: str
    password: str

class UserSignUpRequest(BaseModel):
    username: str
    password: str
    email: str
    

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login")
async def login(request: LoginRequest):
    # Implement your login logic here
    if request.username == "admin" and request.password == "password":
        return {"message": "Login successful"}
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")


@router.post("/register", response_model=UserSignUpRequest)
async def register(request: UserSignUpRequest):

    request_data = request.model_dump()
    

 
    return UserSignUpRequest(username=request.username, email=request.email)