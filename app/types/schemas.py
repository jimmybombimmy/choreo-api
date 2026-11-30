from typing import TypeAlias, Sequence
from pydantic import BaseModel, HttpUrl
from typing import Generic, TypeVar


from app.schemas.user import UserOut
from app.types.query_params import Offset, Order, UserFilter
from test.unit.mocks import FakeModelOut

# to be extended as more shemas are created
ChoreoSchema: TypeAlias = UserOut | FakeModelOut  # Unit testing only

T = TypeVar("T")


class GetAllPaginatedBaseResponse(BaseModel):
    page_size: int
    total_count: int
    next: HttpUrl | None
    previous: HttpUrl | None
    offset: Offset
    order: Order


class GetAllPaginatedResponse(GetAllPaginatedBaseResponse, Generic[T]):
    sort_by: UserFilter  # This shouldn't be specific to User - fix when adding other endpoints
    results: Sequence[T]


class GetAllPaginatedUserResponse(GetAllPaginatedBaseResponse):
    sort_by: UserFilter  # This shouldn't be specific to User - fix when adding other endpoints
    results: Sequence[UserOut]
