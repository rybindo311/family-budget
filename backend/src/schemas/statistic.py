from datetime import date, datetime
from typing import List, TypeVar

from pydantic import BaseModel, field_validator, model_validator, Field


class DateValidator(BaseModel):
    from_date: date | None = None
    to_date: date | None = None

    @field_validator('from_date')
    @classmethod
    def validate_from_date(cls, from_date: date | None) -> date | None:
        """Проверяет начальную дату выборки."""
        if from_date is not None:
            if from_date > datetime.now().date():
                raise ValueError("from_date can not be greater than today's date")
        return from_date

    @model_validator(mode='after')
    def validate_dates_order(self) -> "DateValidator":
        """Проверяет конечную дату выборки"""
        if self.to_date is not None and self.from_date is not None:
            if self.to_date < self.from_date:
                raise ValueError("to_date can not be less than from_date")
        return self

#====================== Filters models ================
class BaseFilter(DateValidator):
    from_date: date | None = Field(
        None,
        description="Дата начала периода в формате YYYY-MM-DD."
    )
    to_date: date | None = Field(
        None,
        description="Дата конца периода в формате YYYY-MM-DD."
    )

class CategoriesFilterMixin(BaseModel):
    categories: List[str] | None = Field(
        None,
        description="Список категорий."
    )

class UserStatisticFilter(CategoriesFilterMixin, BaseFilter):
    user_id: int | None = Field(
        None,
        description="Id пользователя."
    )

class FamilyStatisticFilter(CategoriesFilterMixin, BaseFilter):
    family_id: int | None = Field(
        None,
        description="Id семьи."
    )

class StatisticsFilter(FamilyStatisticFilter, UserStatisticFilter):
    pass

TransactionsFilterType = TypeVar("TransactionsFilterType", bound=BaseFilter)

#===================== Settings models ===================
class CategoriesSettingsMixin(BaseModel):
    group_by_categories: bool = Field(
        True,
        description="Группировать статистику по категориям?"
    )

class UserStatisticSettings(CategoriesSettingsMixin, UserStatisticFilter):
    pass

class FamilyStatisticSettings(CategoriesSettingsMixin, FamilyStatisticFilter):
    group_by_users: bool = Field(
        True,
        description="Группировать статистику по пользователям?"
    )

class StatisticSettings(FamilyStatisticSettings, UserStatisticSettings):
    pass

StatisticsSettingsType = TypeVar("StatisticsSettingsType", [
    UserStatisticSettings,
    FamilyStatisticSettings,
    StatisticSettings
])

#===================== Response models ===================
class BaseStatisticResponse(BaseModel):
    total_count: int
    total_amount: int

class CategoryStatisticMixin(BaseStatisticResponse):
    name: str

class UserStatisticResponse(BaseStatisticResponse):
    user_id: int
    Username: str
    categories: List[CategoryStatisticMixin] | None

class FamilyStatisticResponse(BaseStatisticResponse):
    family_id: int
    name: str
    categories: List[CategoryStatisticMixin] | None
    users: List[UserStatisticResponse] | None
