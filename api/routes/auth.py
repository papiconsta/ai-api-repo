import os

from fastapi import APIRouter, HTTPException
from pwdlib import PasswordHash

from api.routes.functions import fetchUser, insertIntoDB
from api.routes.schemas import LoginRequest, UserSignUpRequest, UserSignUpResponse
from db.connector import get_db_connector_dependency

SECRET_SERVER_KEY = os.environ["SECRET_SERVER_KEY"]
password_hash = PasswordHash.recommended()

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login(request: LoginRequest):
    raise HTTPException(status_code=501, detail="Not implemented yet")


@router.post("/register", response_model=UserSignUpResponse, status_code=201)
async def register(request: UserSignUpRequest, db: get_db_connector_dependency):
    if await fetchUser(request.username, request.email, db):
        raise HTTPException(status_code=409, detail="Username or email already taken")

    hashed_pwd = password_hash.hash(request.password)
    user = await insertIntoDB(request.username, request.email, hashed_pwd, db)
    return UserSignUpResponse(id=user[0], username=user[1], email=user[2])