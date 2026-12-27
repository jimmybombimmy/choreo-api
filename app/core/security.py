"""This is where any security (JWT/OAuth) will live."""

from datetime import timedelta, datetime
from operator import attrgetter

import jwt
from pwdlib import PasswordHash

from app.core.config import settings
from app.db.base import SessionDep
from app.models.users import User
from app.services.users import fetch_user_by_username
from app.utils.get_datetime_uk import get_datetime_uk

password_hash = PasswordHash.recommended()

SECRET_KEY, ALGORITHM = attrgetter("SECRET_KEY", "ALGORITHM")(settings)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return password_hash.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    time: datetime = get_datetime_uk()
    if expires_delta:
        expire = time + expires_delta
    else:
        expire = time + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def authenticate_user(username: str, password: str, session: SessionDep) -> User | bool:
    user = fetch_user_by_username(username, session)
    if not user:
        verify_password(password, get_password_hash(password))
        raise Exception
    if not verify_password(password, user.password):
        raise Exception
    return user
