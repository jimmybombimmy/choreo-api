from unittest.mock import Mock

import pytest
from uuid import UUID

from fastapi import HTTPException
from fastapi.testclient import TestClient

from sqlalchemy.exc import NoResultFound

from app.main import app
from app.api.v1.users.routes import get_user_by_id
from test.unit.api.v1.users.mocks import users_model_return

from test.unit.mocks import UnacceptableModel


class TestGetUserById:
    class TestExpectedPaths:
        def test_matching_id_returns_user(self, monkeypatch, session_mock):
            id = users_model_return[0].id

            monkeypatch.setattr(
                "app.api.v1.users.routes.get_entry_by_id",
                lambda *args, **kwargs: users_model_return[0],
            )

            response = get_user_by_id(id, session_mock)
            assert response == users_model_return[0]

    class TestErrorPaths:
        def test_user_not_found_returns_noresultsfound_error(
            self, monkeypatch, session_mock
        ):
            random_id = UUID("f635a04c-6b29-4c73-b703-7d8c78776c30")

            monkeypatch.setattr(
                "app.api.v1.users.routes.get_entry_by_id",
                Mock(side_effect=NoResultFound),
            )

            try:
                get_user_by_id(random_id, session_mock)
                assert False
            except HTTPException as e:
                assert e.status_code == 404
                assert e.detail == "User not found"
            except:
                assert False

        def test_bad_id_returns_error(self, monkeypatch, session_mock):
            bad_id = "user123"

            monkeypatch.setattr(
                "app.api.v1.users.routes.get_user_by_id",
                Mock(side_effect=NoResultFound),
            )

            client = TestClient(app=app)

            response = client.get(f"/api/v1/users/{bad_id}")
            assert response.status_code == 422
            assert response.json() == {
                "detail": [
                    {
                        "type": "uuid_parsing",
                        "loc": ["path", "id"],
                        "msg": "Input should be a valid UUID, invalid character: found `u` at 1",
                        "input": "user123",
                        "ctx": {"error": "invalid character: found `u` at 1"},
                    }
                ]
            }

        def test_invalid_model_returns_error(client, monkeypatch, session_mock):
            user_id = UUID("f635a04c-6b29-4c73-b703-7d8c78776c30")

            monkeypatch.setattr(
                "app.api.v1.users.routes.User",
                UnacceptableModel,
            )

            monkeypatch.setattr(
                "app.api.v1.users.routes.get_entry_by_id",
                Mock(side_effect=AttributeError),
            )

            try:
                get_user_by_id(user_id, session_mock)
                assert False
            except HTTPException as e:
                assert e.status_code == 400
                # See get_entry_by_id function for exact error messages that could come back
            except Exception:
                assert False

        def test_bad_model_returns_error(client, monkeypatch, session_mock):
            user_id = UUID("f635a04c-6b29-4c73-b703-7d8c78776c30")

            monkeypatch.setattr(
                "app.api.v1.users.routes.User",
                "bad",
            )

            monkeypatch.setattr(
                "app.api.v1.users.routes.get_entry_by_id",
                Mock(side_effect=AttributeError),
            )

            try:
                get_user_by_id(user_id, session_mock)
                assert False
            except HTTPException as e:
                assert e.status_code == 400
                # See get_entry_by_id function for exact error messages that could come back
            except Exception:
                assert False
