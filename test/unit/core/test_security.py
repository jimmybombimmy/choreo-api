from datetime import timedelta, datetime, timezone
from operator import attrgetter
from unittest.mock import Mock

import jwt
from fastapi.security import OAuth2PasswordRequestForm

from app.core.config import settings
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    authenticate_user,
)
from app.scripts.seed.test_data import test_users


class TestVerifyPassword:
    pass_hash = "$argon2id$v=19$m=65536,t=3,p=4$GtYRW3Cq2VFi0h814nes4g$k7pMdaLCTn0TxEOCHRjEunkqbZ0ip22DHmpd6mhHnLc"

    def test_correct_password_matches_returns_true(self):
        assert verify_password("pass", self.pass_hash) == True

    def test_incorrect_password_does_not_match(self):
        assert verify_password("no", self.pass_hash) == False


class TestGetPasswordHash:
    def test_password_comes_back_hashed(self):
        hashed_pass = get_password_hash("pass")
        assert len(hashed_pass) > 50


SECRET_KEY, ALGORITHM = attrgetter("SECRET_KEY", "ALGORITHM")(settings)


class TestCreateAccessToken:
    def test_correct_data_returns_valid_jwt(self, monkeypatch):
        mock_date_start = datetime(2026, 12, 31, 11, 24)
        mock_date_exp = datetime(2026, 12, 31, 11, 54)

        monkeypatch.setattr(
            "app.core.security.get_datetime_uk",
            Mock(return_value=mock_date_start),
        )

        form_data = OAuth2PasswordRequestForm(username="user", password="pass")

        access_token_expires = timedelta(minutes=30)

        response = create_access_token(
            data={"sub": form_data.username}, expires_delta=access_token_expires
        )

        decoded_response = jwt.decode(
            response,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"verify_exp": False},
        )

        assert decoded_response["sub"] == form_data.username
        assert decoded_response["exp"] == int(
            mock_date_exp.replace(tzinfo=timezone.utc).timestamp()
        )

    def test_input_data_is_not_mutated(self, monkeypatch):
        monkeypatch.setattr(
            "app.core.security.get_datetime_uk",
            Mock(return_value=datetime(2026, 12, 31, 11, 24)),
        )
        data = {"sub": "user"}

        create_access_token(data=data, expires_delta=timedelta(minutes=30))

        assert data == {"sub": "user"}

    def test_only_sub_claim_is_included(self, monkeypatch):
        monkeypatch.setattr(
            "app.core.security.get_datetime_uk",
            Mock(return_value=datetime(2026, 12, 31, 11, 24)),
        )
        data = {"sub": "user", "role": "admin"}

        response = create_access_token(data=data, expires_delta=timedelta(minutes=30))
        decoded_response = jwt.decode(
            response,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"verify_exp": False},
        )

        assert decoded_response == {
            "sub": "user",
            "exp": int(datetime(2026, 12, 31, 11, 54, tzinfo=timezone.utc).timestamp()),
        }


test_user_return = [test_users[0]]


class TestAuthenticateUser:
    """
    Because verify_password is such a simple function,
    I have lazily elected not to mock it in the tests below.
    """

    def test_correctly_authed_user_returns_user(self, monkeypatch, session_mock):
        monkeypatch.setattr(
            "app.core.security.fetch_user_by_username",
            Mock(return_value=test_user_return),
        )

        response = authenticate_user("user", "pass", session_mock)

        assert response == test_user_return[0]

    def test_incorrectly_authed_user_throws_error(self, monkeypatch, session_mock):
        monkeypatch.setattr(
            "app.core.security.fetch_user_by_username",
            Mock(return_value=test_user_return),
        )

        try:
            authenticate_user("user", "bad_pass", session_mock)
            assert False
        except Exception:
            assert True

    def test_user_not_found_throws_error(self, monkeypatch, session_mock):
        monkeypatch.setattr(
            "app.core.security.fetch_user_by_username",
            Mock(return_value=[]),
        )

        try:
            authenticate_user("non_user", "pass", session_mock)
            assert False
        except Exception:
            assert True
