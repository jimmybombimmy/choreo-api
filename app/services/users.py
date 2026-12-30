from collections.abc import Sequence
from typing import List
from uuid import UUID

from app.db.base import SessionDep
from app.models.users import User
from app.services.queries import (
    build_get_all_entries_query,
    get_entries_total_count_query,
    build_get_entry_by_specified_param,
)
from app.services.services import (
    execute_statement,
    get_entry_by_id,
)
from app.types.query_params import Limit, Offset, Order, UserFilter
from app.types.schemas import ChoreoSchema, ChoreoSchemaType


def list_users(
    session: SessionDep,
    offset: Offset,
    limit: Limit,
    filter: UserFilter,
    order: Order,
) -> tuple[Sequence[ChoreoSchema | None], int]:
    statement = build_get_all_entries_query(User, offset, limit, filter, order)
    entries: Sequence[ChoreoSchema | None] = execute_statement(session, statement)

    count_statement = get_entries_total_count_query(User)
    total_count: list[int] = execute_statement(session, count_statement)

    return entries, total_count[0]


def fetch_user_by_username(username: str, session: SessionDep) -> List[User]:
    statement = build_get_entry_by_specified_param(User, "username", username)

    return execute_statement(session, statement)


def fetch_user_by_id(user_id: UUID, session: SessionDep) -> ChoreoSchemaType:
    return get_entry_by_id(user_id, User, session)
