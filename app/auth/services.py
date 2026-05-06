from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db.models import User
from .schemas import UserCreateModel
from .utils import generate_password_hash
from ..errors import UserNotFound


class UserService:
    async def get_user_by_email(self, email: str, session: AsyncSession) -> User | None:
        """ 通过邮箱查询用户，返回ORM对象 """
        stmt = select(User).where(User.email == email)
        result = await session.exec(stmt)   # 注意：result 是一个迭代器
        user = result.one_or_none()

        return user

    async def get_user_by_username(self, username: str, session: AsyncSession) -> User | None:
        """ 通过用户名查询用户，返回ORM对象 """
        stmt = select(User).where(User.username == username)
        result = await session.exec(stmt)   # 注意：result 是一个迭代器
        user = result.one_or_none()

        return user

    async def user_exists(self, email: str, session: AsyncSession) -> bool:
        """ 根据邮箱判断用户是否存在 """
        user = await self.get_user_by_email(email, session)
        return user is not None

    async def create_user(self, user_data: UserCreateModel, session: AsyncSession):
        """ 创建用户 """
        user_data_dict = user_data.model_dump(exclude={'password'})
        new_user = User(**user_data_dict)

        new_user.password_hash = generate_password_hash(user_data.password)
        new_user.role = "user"

        session.add(new_user)
        await session.commit()

        return new_user

    async def update_user(self, user: User, user_data: dict, session: AsyncSession):
        """ 更新用户字段 """
        for k, v in user_data.items():
            setattr(user, k, v)

        await session.commit()
        # await session.refresh(user)

        return user


