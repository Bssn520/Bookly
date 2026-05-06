import logging
from typing import List

from sqlmodel import select, desc
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import HTTPException, status

from app.db.models import Review
from app.auth.services import UserService
from app.books.service import BookService
from .schemas import ReviewCreateModel

user_service = UserService()
book_service = BookService()

class ReviewService:
    async def add_review_to_book(
            self,
            user_email: str,
            book_uid: str,
            review_data: ReviewCreateModel,
            session: AsyncSession
    ) -> Review:
        """ 向某本书中添加一条评论 """
        try:
            book = await book_service.get_book(book_uid, session)
            user = await user_service.get_user_by_email(user_email, session)

            if not book:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

            review_data_dict = review_data.model_dump()
            new_review = Review(
                **review_data_dict
            )

            new_review.user = user
            new_review.book = book

            session.add(new_review)
            await session.commit()

            return new_review

        except Exception as e:
            logging.exception(e)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Oops ... something went wrong"
            )

    async def get_review_by_uid(self, review_uid: str, session: AsyncSession) -> Review:
        """ 通过 Review.uid 获取某条评论 """
        stmt = select(Review).where(Review.uid == review_uid)
        result = await session.exec(stmt)

        return result.one_or_none()

    async def get_all_reviews(self, session: AsyncSession):
        """ 获取reviews表中的全部评论 """
        stmt = select(Review).order_by(desc(Review.created_at))
        result = await session.exec(stmt)

        return result.all()

    async def delete_review_from_book(self, review_uid: str, user_email: str, session: AsyncSession):
        """ 根据 Review.uid 删除某条评论 """
        user = user_service.get_user_by_email(user_email, session)
        review = await self.get_review_by_uid(review_uid, session)

        if not review or (review.user != user):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Can not delete this review")

        await session.delete(review)
        await session.commit()


