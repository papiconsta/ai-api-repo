from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.security import OAuth2PasswordRequestForm
from psycopg.errors import UniqueViolation
from pwdlib import PasswordHash

from api.routes.functions import create_access_token, fetchUser, fetchUserForLogin, insertIntoDB
from api.routes.schemas import TokenResponse, UserSignUpRequest, UserSignUpResponse
from db.connector import get_db_connector_dependency

############### Config Space
password_hash = PasswordHash.recommended()

############### Routers ########################

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: get_db_connector_dependency):
    # user is (id, password_hash) or None
    user = await fetchUserForLogin(form.username, db)
    # if user is None, verify is skipped (short-circuit), so we never touch user[1]
    if user is None or not await run_in_threadpool(password_hash.verify, form.password, user[1]):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_access_token(str(user[0])))

@router.post("/register", response_model=UserSignUpResponse, status_code=201)
async def register(request: UserSignUpRequest, db: get_db_connector_dependency):
    if await fetchUser(request.username, request.email, db):
        raise HTTPException(status_code=409, detail="Username or email already taken")

    # before : hashed_pwd = password_hash.hash(request.password)
    # this runs a seperate threat in order to run argon2 function.
    hashed_pwd = await run_in_threadpool(password_hash.hash, request.password)

    try:
        user = await insertIntoDB(request.username, request.email, hashed_pwd, db)
    except UniqueViolation:
        # we use this way for race condition in the database for example someone pushes the singup 2 times...
        raise HTTPException(status_code=409, detail="Username or email already taken")
    return UserSignUpResponse(id=user[0], username=user[1], email=user[2])
