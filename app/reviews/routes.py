from fastapi import APIRouter, Depends, status, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.auth.schemas import UserModel
from .schemas import ReviewCreateModel
from .service import ReviewService
from ..auth.dependencies import get_current_user, RoleChecker
from ..db.main import get_session

review_service = ReviewService()
admin_role_checker = Depends(RoleChecker(['admin']))
user_role_checker = Depends(RoleChecker(['user', 'admin']))

review_route = APIRouter()

@review_route.get("/", dependencies=[admin_role_checker])
async def get_all_reviews(session: AsyncSession = Depends(get_session)):
    """ 获取 reviews 数据表中的所有评论 """
    reviews = await review_service.get_all_reviews(session)
    return reviews

@review_route.get("/{review_uid}", dependencies=[user_role_checker])
async def get_review_by_uid(
        review_uid: str,
        current_user: UserModel = Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
):
    """ 通过 Review.uid 获取某条评论 """
    review = await review_service.get_review_by_uid(review_uid, session)
    return review

@review_route.post("/book/{book_uid}", dependencies=[user_role_checker])
async def add_review_to_book(
        book_uid: str,
        review_data: ReviewCreateModel,
        current_user: UserModel = Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
):
    """ 向指定书籍添加一条评论 """
    new_review = await review_service.add_review_to_book(current_user.email, book_uid, review_data, session)
    return new_review

@review_route.delete("/{review_uid}", dependencies=[user_role_checker])
async def delete_review_from_book(
        review_uid: str,
        current_user: UserModel = Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
):
    """ 删除一条指定评论 """
    user_email = current_user.email
    await review_service.delete_review_from_book(review_uid, user_email, session)
    return None

