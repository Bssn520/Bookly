from typing import List

from fastapi import APIRouter, Depends, status, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.books.service import BookService
from app.db.main import get_session

from .schemas import Book, BookCreateModel, BookUpdateModel, BookDetailModel
from app.auth.dependencies import AccessTokenBearer, RoleChecker, get_current_user
from app.auth.services import User
from app.errors import (
    BookNotFound
)

book_router = APIRouter()

book_service = BookService()

access_token_bearer = AccessTokenBearer()
admin_role_checker = Depends(RoleChecker(['admin']))
user_role_checker = Depends(RoleChecker(['user', 'admin']))

@book_router.get("/generate_fake_books/{num}", dependencies=[admin_role_checker])
async def generate_fake_books(
        num: int = 3,
        session: AsyncSession = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    user_uid = current_user.uid
    await book_service.generate_fake_books(num, user_uid, session)
    return {}


@book_router.get("/", response_model=List[Book], dependencies=[admin_role_checker])
async def get_all_books(
        session: AsyncSession = Depends(get_session)
):
    books = await book_service.get_all_books(session)
    return books

@book_router.get("/user/{user_uid}", response_model=List[Book], dependencies=[user_role_checker])
async def get_user_books_submissions(
        user_uid: str,
        session: AsyncSession = Depends(get_session)
):
    books = await book_service.get_user_books(user_uid, session)
    return books


@book_router.post("/", status_code=status.HTTP_201_CREATED, response_model=Book, dependencies=[admin_role_checker])
async def create_a_book(
    book_data: BookCreateModel,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> dict:
    user_uid = current_user.uid
    new_book = await book_service.create_book(book_data, user_uid, session)
    return new_book


@book_router.get("/{book_uid}", response_model=BookDetailModel, dependencies=[user_role_checker])
async def get_book(
    book_uid: str,
    session: AsyncSession = Depends(get_session)
) -> Book:
    book = await book_service.get_book(book_uid, session)

    if book:
        return book
    else:
        raise BookNotFound()


@book_router.patch("/{book_uid}", response_model=Book, dependencies=[admin_role_checker])
async def update_book(
    book_uid: str,
    book_update_data: BookUpdateModel,
    session: AsyncSession = Depends(get_session),
) -> Book:
    updated_book = await book_service.update_book(book_uid, book_update_data, session)

    if updated_book is None:
        raise BookNotFound()

    return updated_book


@book_router.delete("/{book_uid}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[admin_role_checker])
async def delete_book(
    book_uid: str,
    session: AsyncSession = Depends(get_session)
):
    book_to_delete = await book_service.delete_book(book_uid, session)

    if book_to_delete is None:
        raise BookNotFound()
    else:
        return {}
