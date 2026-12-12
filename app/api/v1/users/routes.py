from collections.abc import Sequence
from uuid import UUID

from fastapi import APIRouter, HTTPException

from sqlalchemy.exc import NoResultFound

from app.api.v1.pagination import build_paginated_response
from app.db.base import SessionDep
from app.models.users import User
from app.schemas.user import UserOut
from app.services.services import execute_statement, get_entry_by_id
from app.services.queries import (
    build_get_all_entries_query,
    get_entries_total_count_query,
)
from app.types.models import ChoreoModel
from app.types.schemas import (
    ChoreoSchema,
    GetAllPaginatedResponse,
    GetAllPaginatedUserResponse,
)
from app.types.query_params import Offset, Limit, Order, UserFilter

router = APIRouter(prefix="/users", tags=["users"])


"""
To do - get_all_users
- add classes for happy path and error tests to unit tests
- create error tests
    - If params are incorrect
    - For potential errors that would come back from functions it calls
    - Create consistent database errors
To do - get_user_by_id
- Why are there no unit tests for this route?
    - Check if there was at one point
"""


@router.get(
    "/",
    response_model=GetAllPaginatedUserResponse,
)
def get_all_users(
    session: SessionDep,
    offset: Offset = 0,
    limit: Limit = 50,
    filter: UserFilter = "created_at",
    order: Order = Order.asc,  # required rather than UnaryExpressions.asc as that will cause errors as a query param
) -> GetAllPaginatedResponse[UserOut]:

    get_all_statement = build_get_all_entries_query(User, offset, limit, filter, order)
    entries: Sequence[ChoreoSchema | None] = execute_statement(
        session, get_all_statement
    )

    count_statement = get_entries_total_count_query(User)
    total_count: list[int] = execute_statement(session, count_statement)

    paginated_response = build_paginated_response(
        model_name="users",
        offset=offset,
        limit=limit,
        filter=filter,
        order=order,
        total_count=total_count[0],
        entries=entries,
    )

    return paginated_response


@router.get("/{id}", response_model=UserOut)
def get_user_by_id(
    id: UUID,
    session: SessionDep,
) -> ChoreoModel:

    try:
        entry = get_entry_by_id(id, User, session)
    except NoResultFound:
        raise HTTPException(status_code=404, detail="User not found")
    except AttributeError:
        raise HTTPException(
            status_code=400, detail="Incorrect fields returned for User"
        )
    # errors for is_active user to come

    return entry
