from fastapi import APIRouter

from .auth.routes import router as auth_router
from .users.routes import router as users_router
from .task_types.routes import router as task_types_router

# from .test_auth.routes import router as test_auth_router

api_router = APIRouter(
    prefix="/api/v1",
    tags=["v1"],
    responses={404: {"description": "Not found"}},
)

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(task_types_router)
# api_router.include_router(test_auth_router)
