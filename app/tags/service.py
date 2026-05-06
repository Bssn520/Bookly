
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, desc

from app.db.models import Tag, Book
from .schemas import TagAddModel, TagCreateModel
from app.books.service import BookService
from app.errors import (
    BookNotFound, TagAlreadyExists, TagNotFound
)

book_service = BookService()


class TagService:
    async def get_tags(self, session: AsyncSession):
        """ 获取数据库中的所有 tags """

        stmt = select(Tag).order_by(desc(Tag.created_at))

        tags = await session.exec(stmt)

        return tags.all()

    async def add_tags_to_book(self, book_uid: str, tag_data: TagAddModel, session: AsyncSession) -> Book:
        """ 向某本书添加 tags """

        book = await book_service.get_book(book_uid, session)
        if not book:
            raise BookNotFound()

        # 判断每个 tag 是否存在，若不存在则创建；若存在，则添加到 book.tags 列表
        for tag_item in tag_data.tags:
            stmt = select(Tag).where(Tag.name == tag_item.name)
            result = await session.exec(stmt)

            tag = result.one_or_none()
            if not tag:
                tag = Tag(name=tag_item.name)

            book.tags.append(tag)

        session.add(book)
        await session.commit()
        await session.refresh(book)
        return book

    async def get_tag_by_uid(self, tag_uid: str, session: AsyncSession) -> Tag | None:
        """ 通过 Tag.uid 获取一个 tag """

        stmt = select(Tag).where(Tag.uid == tag_uid)

        result = await session.exec(stmt)

        return result.one_or_none()

    async def create_tag(self, tag_data: TagCreateModel, session: AsyncSession) -> Tag:
        """ 创建一个 tag """

        result = await session.exec(select(Tag).where(Tag.name == tag_data.name))
        tag = result.one_or_none()

        if tag:
            raise TagAlreadyExists()

        new_tag = Tag(name=tag_data.name)

        session.add(new_tag)
        await session.commit()

        return new_tag

    async def update_tag(self, tag_uid: str, tag_update_data: TagCreateModel, session: AsyncSession) -> Tag:
        """ 根据 Tag.uid 更新 tag """

        tag = await self.get_tag_by_uid(tag_uid, session)
        if not tag:
            raise TagNotFound()

        tag_update_data_dict = tag_update_data.model_dump()
        for k, v in tag_update_data_dict.items():
            setattr(tag, k, v)

            await session.commit()
            await session.refresh(tag)

        return tag

    async def delete_tag(self, tag_uid: str, session: AsyncSession):
        """ 根据 Tag.uid 删除 tag """

        tag = await self.get_tag_by_uid(tag_uid, session)
        if not tag:
            raise TagNotFound()

        await session.delete(tag)

        await session.commit()





