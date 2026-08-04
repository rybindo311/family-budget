from fastapi import FastAPI, Query

from src.schemas.base import ResponseUserSchema
from src.schemas.statistic import UserStatisticSettings, UserStatisticResponse, UserStatisticFilter, \
    FamilyStatisticFilter, FamilyStatisticSettings, FamilyStatisticResponse
from src.seed import populate_database
from src.services import TransactionServiceDep, StatisticServiceDep, UserServiceDep

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/user")
async def get_user_by_id(
        servise: UserServiceDep,
        id: int
) -> ResponseUserSchema:
    return await servise.get_by_id(id)


@app.get("/stats/user/transactions")
async def get_user_transactions(
        service: StatisticServiceDep,
        filters: UserStatisticFilter = Query()
):
    return await service.get_user_transactions(filters)

@app.get("/stats/user/statistics")
async def get_user_statistics(
        service: StatisticServiceDep,
        settings: UserStatisticSettings = Query()
):
    return await service.get_user_statistics(settings)

@app.get("/stats/family/transactions")
async def get_family_transactions(
        service: StatisticServiceDep,
        filters: FamilyStatisticFilter = Query()
) -> list[UserStatisticResponse]:
    return await service.get_family_transactions(filters)

@app.get("/stats/family/statistics")
async def get_family_statistics(
        service: StatisticServiceDep,
        settings: FamilyStatisticSettings = Query()
) -> list[FamilyStatisticResponse]:
    return await service.get_family_statistis(settings)


@app.get("/1")
async def database_setup():
    await populate_database()


