from datetime import timedelta
from typing import Annotated
from operator import attrgetter

from sqlalchemy.exc import OperationalError
from fastapi import Depends, APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.config import settings
from app.core.security import authenticate_user, create_access_token
from app.db.base import SessionDep
from app.models.auth import Token

ACCESS_TOKEN_EXPIRE_MINUTES = attrgetter("ACCESS_TOKEN_EXPIRE_MINUTES")(settings)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token")
async def login_for_access_token(
    session: SessionDep,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    try:
        authenticate_user(form_data.username, form_data.password, session)
    except OperationalError as e:
        raise e
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": form_data.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")
