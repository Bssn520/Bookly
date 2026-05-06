from datetime import datetime, date
import uuid
from typing import Optional, List

from sqlmodel import SQLModel, Field, Column, Relationship
from sqlalchemy.dialects import postgresql as pg



class BookTag(SQLModel, table=True):
    __tablename__ = "book_tags"

    book_uid: uuid.UUID = Field(default=None, foreign_key="books.uid", primary_key=True)
    tag_uid: uuid.UUID = Field(default=None, foreign_key="tags.uid", primary_key=True)

class Tag(SQLModel, table=True):
    __tablename__ = "tags"

    uid: uuid.UUID = Field(sa_column=Column(
        pg.UUID,  # 指定数据类型
        nullable=False,
        primary_key=True,
        default=uuid.uuid4  # 函数指针，表示默认值从该函数生成
    ))
    name: str = Field(sa_column=Column(pg.VARCHAR, nullable=False))

    books: List["Book"] = Relationship(
        link_model=BookTag,
        back_populates="tags",
        sa_relationship_kwargs={"lazy": "selectin"}
    )  # Tag.books <--> Book.tags 相互对应

    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now, onupdate=datetime.now))

    def __repr__(self):
        return f"<Tag {self.name}>"



class Book(SQLModel, table=True):
    __tablename__ = "books"

    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4      # 这里不加括号
        )
    )
    title: str
    author: str
    publisher: str
    published_date: date
    page_count: int
    language: str
    user_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="users.uid")

    user: Optional["User"] = Relationship(back_populates="books")   # Book.user <--> User.books 相互对应
    reviews: List["Review"] = Relationship(
        back_populates="book",
        sa_relationship_kwargs={'lazy': 'selectin'}
    )           # Book.reviews <--> Review.book 相互对应

    tags: List[Tag] = Relationship(
        link_model=BookTag,
        back_populates="books",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    created_at: datetime = Field(
        sa_column=Column(
        pg.TIMESTAMP,
        default=datetime.now
    ))
    update_at: datetime = Field(
        sa_column=Column(
        pg.TIMESTAMP,
        default=datetime.now
    ))

    def __repr__(self):
        return f"<Book {self.title}>"



class User(SQLModel, table=True):
    __tablename__ = "users"

    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,                # 指定数据类型
            nullable=False,
            primary_key=True,
            default=uuid.uuid4      # 函数指针，表示默认值从该函数生成
        )
    )
    username: str = Field(unique=True)
    password_hash: str = Field(exclude=True) # 在序列化（如.model_dump() 或.model_dump_json()）时排除该字段，不出现在输出结果中
    email: str = Field(unique=True)
    nick_name: str = ""
    is_verified: bool = False
    role: str = Field(sa_column=Column(pg.VARCHAR, nullable=False, server_default="user"))
    books: List["Book"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={'lazy': 'selectin'}
    )           # User.books <--> Book.user 相互对应
    reviews: List["Review"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={'lazy': 'selectin'}
    )           # User.reviews <--> Review.user 相互对应

    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now, onupdate=datetime.now))

    def __repr__(self):
        return f"<User {self.username}>"



class Review(SQLModel, table=True):
    __tablename__ = "reviews"

    uid: uuid.UUID = Field(sa_column=Column(
        pg.UUID,  # 指定数据类型
        nullable=False,
        primary_key=True,
        default=uuid.uuid4  # 函数指针，表示默认值从该函数生成
    ))

    book_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="books.uid")     # Reviews.book_uid <--> Book.uid
    user_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="users.uid")     # Reviews.user_uid <--> User.uid
    review_text: str
    rating: int = Field(ge=0, le=5, description="书籍评分 0~5 之间，只接受整数")

    user: Optional[User] = Relationship(back_populates="reviews")            # Review.user <--> User.reviews 相互对应
    book: Optional[Book] = Relationship(back_populates="reviews")            # Review.book <--> Book.reviews 相互对应

    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now, onupdate=datetime.now))

    def __repr__(self):
        return f"<Review for book {self.book_uid} by user {self.user_uid}>"
