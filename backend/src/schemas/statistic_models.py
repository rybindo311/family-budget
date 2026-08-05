from datetime import date, datetime, UTC

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class DateValidator(BaseModel):
    from_date: date | None = None
    to_date: date | None = None

    @field_validator("from_date")
    @classmethod
    def validate_from_date(cls, from_date: date | None) -> date | None:
        """Проверяет начальную дату выборки."""
        if from_date is not None and from_date > datetime.now(UTC).date():
            raise ValueError("from_date can not be greater than today's date")
        return from_date

    @model_validator(mode="after")
    def validate_dates_order(self) -> DateValidator:
        """Проверяет конечную дату выборки"""
        if self.to_date is not None:
            if self.from_date is not None and self.to_date < self.from_date:
                raise ValueError("to_date can not be less than from_date")
            elif self.to_date > datetime.now(UTC).date():
                raise ValueError("to_date can not be greater than today's date")
        return self


# ====================== Filters models ================
class BaseFilter(DateValidator):
    from_date: date | None = Field(
        None, description="Дата начала периода в формате YYYY-MM-DD."
    )
    to_date: date | None = Field(
        None, description="Дата конца периода в формате YYYY-MM-DD."
    )


class CategoriesFilterMixin(BaseModel):
    categories: list[str] | None = Field(None, description="Список категорий.")


class UserStatisticFilter(CategoriesFilterMixin, BaseFilter):
    model_config = ConfigDict(extra="ignore")

    user_id: int | None = Field(None, description="Id пользователя.")


class FamilyStatisticFilter(CategoriesFilterMixin, BaseFilter):
    model_config = ConfigDict(extra="ignore")

    family_id: int | None = Field(None, description="Id семьи.")


class StatisticsFilter(FamilyStatisticFilter, UserStatisticFilter):
    pass


# ===================== Settings models ===================
class CategoriesSettingsMixin(BaseModel):
    group_by_categories: bool = Field(
        True, description="Группировать статистику по категориям?"
    )


class UserStatisticSettings(CategoriesSettingsMixin, UserStatisticFilter):
    pass


class FamilyStatisticSettings(CategoriesSettingsMixin, FamilyStatisticFilter):
    group_by_users: bool = Field(
        True, description="Группировать статистику по пользователям?"
    )


class StatisticSettings(FamilyStatisticSettings, UserStatisticSettings):
    pass


# ===================== Response models ===================
class BaseStatisticResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    count: int
    amount: int


class CategoryStatisticMixin(BaseStatisticResponse):
    category: str


class UserStatisticResponse(BaseStatisticResponse):
    user_id: int
    username: str
    categories: list[CategoryStatisticMixin] | None = None


class FamilyStatisticResponse(BaseStatisticResponse):
    family_id: int
    family_name: str
    categories: list[CategoryStatisticMixin] | None = None
    users: list[UserStatisticResponse] | None = None
