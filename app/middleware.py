import time
import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

# 关闭 uvicorn 本身的日志输出
logger = logging.getLogger('uvicorn.access')
logger.disabled = True

def register_all_middleware(app: FastAPI):

    @app.middleware('http')
    async def custom_logging(request: Request, call_next):
        start_time = time.time()

        response = await call_next(request)
        processing_time = time.time() - start_time

        message = f"{request.client.host}:{request.client.port} -  {request.method} - {request.url.path} ---> {response.status_code} | completed after {processing_time:.3f}s"
        print(message)

        return response

    """  使用中间件作为鉴权机制示例，它会保护所有 api，包括比如 login
    @app.middleware('http')
    async def auth(request: Request, call_next):
        if not 'Authorization' in request.headers:
            return JSONResponse(
                content={
                    "message": "Not Authenticated",
                    "solution": "Please provide a valid token"
                },
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        response = await call_next(request)

        return response
    """

    app.add_middleware(
        CORSMiddleware,
        allow_origins= ["*"],
        allow_methods= ["*"],
        allow_headers= ["*"],
        allow_credentials= True
    )

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "bookly-api-gzq8.onrender.com"],
    )