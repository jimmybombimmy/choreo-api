import datetime
from uuid import UUID

from app.models.users import User

users_model_return = [
    User(
        email="test1@user.com",
        username="test-user1",
        created_at=datetime.datetime(2026, 11, 26, 6, 0, 41, 151115),
        id=UUID("852eac54-4d78-4f97-b311-6218d9ad1210"),
        updated_at=None,
    ),
    User(
        email="test2@user.com",
        username="test-user2",
        created_at=datetime.datetime(2026, 11, 26, 6, 0, 41, 151152),
        id=UUID("a29526fd-998e-4c06-ac81-4702250e4c50"),
        updated_at=None,
    ),
    User(
        email="test3@user.com",
        username="test-user3",
        created_at=datetime.datetime(2026, 11, 26, 6, 0, 41, 151171),
        id=UUID("620f33ab-afbe-4f06-b318-4032c1e79801"),
        updated_at=None,
    ),
]
