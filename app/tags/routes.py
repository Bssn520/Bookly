from typing import List

from fastapi import APIRouter, Depends, status, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.auth.schemas import UserModel
from .schemas import TagCreateModel, TagAddModel, TagModel
from .service import TagService
from ..auth.dependencies import get_current_user, RoleChecker
from ..books.schemas import Book
from ..db.main import get_session
from ..errors import TagNotFound

tag_router = APIRouter()

tag_service = TagService()

admin_role_checker = Depends(RoleChecker(['admin']))
user_role_checker = Depends(RoleChecker(['user', 'admin']))



@tag_router.get("/", dependencies=[user_role_checker], response_model=List[TagModel])
async def get_all_tags(session: AsyncSession = Depends(get_session)):
    tags = await tag_service.get_tags(session)

    return tags

@tag_router.get("/{tag_uid}", dependencies=[user_role_checker])
async def get_tag_by_uid(tag_uid: str, session: AsyncSession = Depends(get_session)):
    tag = await tag_service.get_tag_by_uid(tag_uid, session)
    if not tag:
        raise TagNotFound
    return tag

@tag_router.post(
    "/",
    dependencies=[user_role_checker],
    response_model=TagModel,
    status_code=status.HTTP_201_CREATED
)
async def create_tag(tag_data: TagCreateModel, session: AsyncSession = Depends(get_session)):
    new_tag = await tag_service.create_tag(tag_data, session)
    return new_tag

@tag_router.post("/book/{book_uid}/tags", dependencies=[user_role_checker], response_model=Book)
async def add_tags_to_book(
        book_uid: str,
        tags_data: TagAddModel,     # 注意这是一个列表，内含多个 TagCreateModel
        session: AsyncSession = Depends(get_session)
):
    book = await tag_service.add_tags_to_book(book_uid, tags_data, session)
    return book

@tag_router.put("/{tag_uid}", dependencies=[user_role_checker], response_model=TagModel)
async def update_tag(
        tag_uid: str,
        update_tag_data: TagCreateModel,
        session: AsyncSession = Depends(get_session)
):
    updated_tag = await tag_service.update_tag(tag_uid, update_tag_data, session)
    return updated_tag

@tag_router.delete("/{tag_uid}", dependencies=[user_role_checker], status_code=status.HTTP_204_NO_CONTENT)
async def delete_a_tag(
        tag_uid: str,
        session: AsyncSession = Depends(get_session)
):
    await tag_service.delete_tag(tag_uid, session)


