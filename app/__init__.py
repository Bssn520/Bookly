from contextlib import asynccontextmanager

from sqlmodel import text
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import FastAPI, status, HTTPException, Depends
from fastapi.responses import JSONResponse

from app.db.main import init_db, get_session
from app.db.redis import token_blocklist
from app.books.routes import book_router
from app.auth.routes import auth_router
from app.reviews.routes import review_route
from app.tags.routes import tag_router
from .errors import register_all_errors
from .middleware import register_all_middleware

version = "v1"
version_prefix =f"/api/{version}"
description = """
A REST API for a book review web service.

This REST API is able to:
- Create Read Update And delete books
- Add reviews to books
- Add tags to Books e.t.c.
"""

@asynccontextmanager
async def life_span(app: FastAPI):
    print("server is starting ...")
    await init_db()
    yield

    print("server already stopped.")


app = FastAPI(
    title="Bookly",
    description=description,
    version=version,
    lifespan=life_span,
    terms_of_service="https://example.com",
    docs_url=f"/api/{version}/docs",
    redoc_url=f"/api/{version}/redoc",
    contact={"Author": "Luke", "email": "Bssn007@duck.com"}
)

# 注册全局的异常处理器
register_all_errors(app)
# 注册中间件
register_all_middleware(app)

@app.get("/healthz")
async def health_check(session: AsyncSession = Depends(get_session)):
    try:
        await session.exec(text("SELECT 1"))  # 检查数据库
        await token_blocklist.ping()            # 检查 Redis
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ok", "version": version}
        )
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "unavailable", "version": version}
        )

app.include_router(book_router, prefix=f"{version_prefix}/book", tags=["book"])
app.include_router(auth_router, prefix=f"{version_prefix}/auth", tags=["auth"])
app.include_router(review_route, prefix=f"{version_prefix}/review", tags=["review"])
app.include_router(tag_router, prefix=f"{version_prefix}/tag", tags=["tag"])

