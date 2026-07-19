from datetime import datetime
from typing import TypeVar

from pydantic import BaseModel, ConfigDict, Field, EmailStr




__all__ = [
    "CreateUserSchema", "UpdateUserSchema", "ResponseUserSchema",
    "CreateFamilySchema", "UpdateFamilySchema", "ResponseFamilySchema",
    "CreateTransactionSchema", "UpdateTransactionSchema", "ResponseTransactionSchema",
    "CreateSchemaType", "UpdateSchemaType", "ResponseSchemaType"
]

#=========== Base schemas ===========
class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class CreateSchema (BaseSchema):
    pass

class UpdateSchema (BaseSchema):
    id: int

class ResponseSchema (BaseSchema):
    pass

#=========== User schemas ===========
class CreateUserSchema(CreateSchema):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=50)
    email: EmailStr | None = Field(None)

class UpdateUserSchema(UpdateSchema):
    username: str | None = Field(None, min_length=3, max_length=50)
    password: str | None = Field(None, min_length=6, max_length=50)
    email: EmailStr | None = Field(None)
    is_active: bool | None = Field(None)
    family_id: int | None = Field(None)
    is_admin: bool | None = Field(None)

class ResponseUserSchema(ResponseSchema):
    id: int
    username: str
    email: EmailStr | None = None
    is_active: bool
    family_id: int | None = None
    is_admin: bool

#=========== Family schemas ==============
class CreateFamilySchema(CreateSchema):
    name: str = Field(..., min_length=3, max_length=50)
    admin_id: int = Field(...)

class UpdateFamilySchema(UpdateSchema):
    name: str | None = Field(None, min_length=3, max_length=50)
    admin_id: int | None = Field(None)
    is_active: bool | None = Field(None)

class ResponseFamilySchema(ResponseSchema):
    id: int
    name: str
    admin_id: int
    is_active: bool

#=========== Transaction schemas ===========
class CreateTransactionSchema(CreateSchema):
    amount: int = Field(..., gt=0)
    category: str = Field(...)
    user_id: int

class UpdateTransactionSchema(UpdateSchema):
    amount: int | None = Field(None, gt=0)
    category: str | None = Field(None)

class ResponseTransactionSchema(ResponseSchema):
    id: int
    amount: int
    category: str
    user_id: int
    created_at: datetime

#===================== Types ================
SchemaType = TypeVar("SchemaType", bound=BaseSchema)
CreateSchemaType = TypeVar("CreateSchemaType", bound=CreateSchema)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=UpdateSchema)
ResponseSchemaType = TypeVar("ResponseSchemaType", bound=ResponseSchema)
