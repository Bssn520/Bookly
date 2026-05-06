import uuid
from datetime import datetime
from typing import List

from pydantic import BaseModel, EmailStr, Field

from app.books.schemas import Book
from app.reviews.schemas import ReviewModel
from app.tags.schemas import TagModel


class UserCreateModel(BaseModel):
    username: str = Field(default="210", max_length=8, description="用户名")           # todo 移除默认值
    password: str = Field(default="lukeluke", max_length=28, description="明文密码")
    email: EmailStr = "2101946303@qq.com"



class UserModel(BaseModel):
    uid: uuid.UUID
    username: str
    password_hash: str = Field(exclude=True) # 在序列化（如.model_dump() 或.model_dump_json()）时排除该字段，不出现在输出结果中
    email: str
    nick_name: str
    is_verified: bool = False

    created_at: datetime
    updated_at: datetime



class UserBooksModel(UserModel):
    books: List[Book]
    reviews: List[ReviewModel]



class UserLogin(BaseModel):
    email: str = Field(default="luke@mail.com", max_length=255)         # todo 移除默认值
    password: str = Field(default="lukeluke", min_length=8)



class EmailModel(BaseModel):
    addresses: List[str]



class PasswordResetRequestModel(BaseModel):
    email: str

class PasswordModel(BaseModel):
    new_password: str = Field(min_length=8)
    confirm_new_password: str = Field(min_length=8)
