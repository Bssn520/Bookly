import uuid
from datetime import datetime

from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, desc

from app.db.models import Book
from .schemas import BookCreateModel, BookUpdateModel
from app.faker_data import generate_books


class BookService:
    async def generate_fake_books(self, num: int, user_uid: uuid.UUID, session: AsyncSession):
        book_data_dict = [generate_books() for _ in range(num)]

        for book_dict in book_data_dict:
            new_book = Book(**book_dict)
            new_book.published_date = datetime.strptime(book_dict['published_date'], "%Y-%m-%d")
            new_book.user_uid = user_uid

            session.add(new_book)

        await session.commit()

        return {}

    async def get_all_books(self, session: AsyncSession):
        stmt = select(Book).order_by(desc(Book.created_at))
        ret = await session.exec(stmt)

        return ret.all()

    async def get_user_books(self, user_uid: str, session: AsyncSession):
        stmt = (
            select(Book)
            .where(Book.user_uid == user_uid)
            .order_by(desc(Book.created_at))
        )
        ret = await session.exec(stmt)

        return ret.all()

    async def get_book(self, book_uid: str, session: AsyncSession) -> Book | None:
        stmt = select(Book).where(Book.uid == book_uid)
        ret = await session.exec(stmt)

        return ret.one_or_none()

    async def create_book(self, book_data: BookCreateModel, user_uid: uuid.UUID, session: AsyncSession):
        book_data_dict = book_data.model_dump()     # 从对象转为字典
        new_book = Book(**book_data_dict)
        new_book.published_date = datetime.strptime(book_data_dict['published_date'], "%Y-%m-%d")
        new_book.user_uid = user_uid

        session.add(new_book)
        await session.commit()

        return new_book

    async def update_book(self, book_uid: str, update_data: BookUpdateModel, session: AsyncSession) -> Book | None:
        book_to_update = await self.get_book(book_uid, session)     # 把记录的旧数据拿出来
        if not book_to_update: return None

        book_data_dict = update_data.model_dump()                   # 将新数据转为字典
        for k, v in book_data_dict.items():
            setattr(book_to_update, k, v)
        # 提交事务
        await session.commit()
        # 刷新数据库
        await session.refresh(book_to_update)

        return book_to_update

    async def delete_book(self, book_uid: str, session: AsyncSession):
        book_to_del = await self.get_book(book_uid, session)  # 把记录的旧数据拿出来
        if not book_to_del: return None

        # 删除操作
        await session.delete(book_to_del)
        await session.commit()

        return {}

