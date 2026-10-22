import os
from datetime import timedelta, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from jose import jwt, JWTError
import models
import bcrypt
from app.schemas.user_schema import UserOut
from sqlalchemy.orm import Session
from database import get_db
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from passlib.context import CryptContext
from starlette import status
from typing import Annotated, Any
from app.schemas.auth_schema import Token, CreateUserRequest

router = APIRouter(prefix="/auth", tags=["auth"])

SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM')

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")

db_dependency = Annotated[Session, Depends(get_db)]


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_account(user: CreateUserRequest, db: Session = Depends(get_db)):
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    user_model = models.User(username=user.username, email=user.email, password=hashed_password)
    db.add(user_model)
    db.commit()
    db.refresh(user_model)

    return user_model


@router.post("/token", response_model=Token, status_code=status.HTTP_200_OK)
def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    user = authenticate_user(form_data.username, form_data.password, db)

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Something went wrong! Try Again (Y/N)? ")

    token = create_access_token(str(user.username), str(user.id), timedelta(minutes=30))
    return {"access_token": token, "token_type": "Bearer"}

def authenticate_user(username: str, password: str, db: db_dependency):
    user = db.query(models.User).filter(models.User.username == username).first()

    if not user:
        return False
    if not bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
        return False
    else:
        return user

def create_access_token(username: str, user_id: str, expires_delta: timedelta):
    expires = datetime.now(timezone.utc) + expires_delta
    encode: dict[str, Any] = {'sub': username, 'id': user_id, 'exp': expires}

    return jwt.encode(encode, str(SECRET_KEY), algorithm=str(ALGORITHM))

def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, str(SECRET_KEY), algorithms=[ALGORITHM])
        username: str = payload["sub"]
        user_id: str = payload["id"]

        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")

        return {"username": username, "user_id": user_id}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Something went wrong. Try again!")