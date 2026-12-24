from uuid import UUID

from fastapi import APIRouter, HTTPException

from sqlalchemy.exc import NoResultFound

from app.api.v1.pagination import build_paginated_response
from app.db.base import SessionDep
from app.schemas.user import UserOut
from app.services.users import fetch_user_by_id, list_users
from app.types.schemas import GetAllPaginatedResponse, GetAllPaginatedUserResponse
from app.types.query_params import Offset, Limit, Order, UserFilter

router = APIRouter(prefix="/users", tags=["users"])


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

    entries, total_count = list_users(session, offset, limit, filter, order)

    paginated_response = build_paginated_response(
        model_name="users",
        offset=offset,
        limit=limit,
        filter=filter,
        order=order,
        total_count=total_count,
        entries=entries,
    )

    return paginated_response


@router.get("/{id}")
def get_user_by_id(
    id: UUID,
    session: SessionDep,
) -> UserOut:

    try:
        entry = fetch_user_by_id(id, session)
    except NoResultFound:
        raise HTTPException(status_code=404, detail="User not found")
    except AttributeError:
        raise HTTPException(status_code=400)

    # errors for is_active user to come

    return entry
