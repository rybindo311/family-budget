from fastapi import FastAPI, Query

from src.dto import UserDTO
from src.exception_handlers import register_exception_handlers
from src.schemas.base import ResponseUserSchema
from src.schemas.statistic_models import (
    FamilyStatisticFilter,
    FamilyStatisticResponse,
    FamilyStatisticSettings,
    UserStatisticFilter,
    UserStatisticResponse,
    UserStatisticSettings,
)
from src.services import StatisticServiceDep, UserServiceDep

app = FastAPI()
register_exception_handlers(app)


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/user", response_model=ResponseUserSchema)
async def get_user_by_id(service: UserServiceDep, id: int) -> UserDTO:
    return await service.get_by_id(id)


@app.get("/stats/user/transactions")
async def get_user_transactions(
    service: StatisticServiceDep, filters: UserStatisticFilter = Query()
):
    return await service.get_user_transactions(filters)


@app.get("/stats/user/statistics")
async def get_user_statistics(
    service: StatisticServiceDep, settings: UserStatisticSettings = Query()
) -> list[UserStatisticResponse]:
    return await service.get_user_statistics(settings)


@app.get("/stats/family/transactions")
async def get_family_transactions(
    service: StatisticServiceDep, filters: FamilyStatisticFilter = Query()
):
    return await service.get_family_transactions(filters)


@app.get("/stats/family/statistics")
async def get_family_statistics(
    service: StatisticServiceDep, settings: FamilyStatisticSettings = Query()
) -> list[FamilyStatisticResponse]:
    return await service.get_family_statistics(settings)
