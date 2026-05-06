from datetime import datetime
from typing import Optional
import uuid

from pydantic import BaseModel, Field


class ReviewModel(BaseModel):
    uid: uuid.UUID

    review_text: str
    rating: int = Field(ge=0, le=5, description="书籍评分 0~5 之间，只接受整数")

    book_uid: Optional[uuid.UUID]     # Reviews.book_id <--> Book.uid
    user_uid: Optional[uuid.UUID]     # Reviews.user_id <--> User.uid

    created_at: datetime
    updated_at: datetime



class ReviewCreateModel(BaseModel):
    review_text: str
    rating: int = Field(ge=0, le=5, description="书籍评分 0~5 之间，只接受整数")