import pytest
from operator import attrgetter

from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings
from app.scripts.seed.test_data import test_users

API_V1_STR = attrgetter("API_V1_STR")(settings)


@pytest.mark.integration
class TestLoginForAccessToken:
    class TestExpectedPaths:
        def test_200_token_is_provided_for_correct_user_data(self):
            client = TestClient(app=app)

            response = client.post(
                url=f"{API_V1_STR}/auth/token",
                data={
                    "username": test_users[0].username,
                    "password": "pass",
                },
            )
            assert response.status_code == 200

            j = response.json()
            assert len(j["access_token"]) > 50
            assert isinstance(j["access_token"], str)
            assert j["token_type"] == "bearer"

    class TestErrorPaths:
        def test_401_token_not_provided_if_user_not_found(self):
            client = TestClient(app=app)

            response = client.post(
                url=f"{API_V1_STR}/auth/token",
                data={
                    "username": "non-existent-user",
                    "password": "pass",
                },
            )
            assert response.status_code == 401
            assert response.json()["detail"] == "Incorrect username or password"

        def test_401_token_not_provided_if_password_is_incorrect(self):
            client = TestClient(app=app)

            response = client.post(
                url=f"{API_V1_STR}/auth/token",
                data={
                    "username": test_users[0].username,
                    "password": "bad_password",
                },
            )
            assert response.status_code == 401
            assert response.json()["detail"] == "Incorrect username or password"

        @pytest.mark.only
        def test_503_database_unavailable(self, bad_session_endpoint_fixture):
            test_user = test_users[0]

            client = TestClient(
                app=app,
            )

            response = client.post(
                url=f"{API_V1_STR}/auth/token",
                params={"session": bad_session_endpoint_fixture},
                data={
                    "username": test_users[0].username,
                    "password": "pass",
                },
            )
            print(f"jjj {response}")

            assert response.status_code == 503
            assert response.json()["detail"] == "Database service unavailable"
