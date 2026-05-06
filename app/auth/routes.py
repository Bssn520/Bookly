import logging
from datetime import datetime, timedelta

from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import APIRouter, HTTPException, Depends, status, BackgroundTasks
from fastapi.responses import JSONResponse
from watchfiles import awatch

from .schemas import UserCreateModel, UserModel, UserLogin, UserBooksModel, EmailModel, PasswordResetRequestModel, \
    PasswordModel
from .services import UserService
from ..config import Config
from ..db.main import get_session
from .utils import create_access_token, decode_token, verify_password_hash, create_url_safe_token, \
    decode_url_safe_token, generate_password_hash
from .dependencies import RefreshTokenBearer, AccessTokenBearer, get_current_user, RoleChecker
from ..db.redis import add_jti_to_blocklist
from app.celery_tasks import send_email

from app.errors import (
    UserAlreadyExists, InvalidCredentials, InvalidToken, UserNotFound, AccountAlreadyVerified,
)

auth_router = APIRouter()

user_service = UserService()

admin_role_checker = Depends(RoleChecker(['admin']))
user_role_checker = Depends(RoleChecker(['user', 'admin']))

@auth_router.post("/send_mail")
async def send_email_router(emails: EmailModel):
    emails = emails.addresses
    subject = "Bookly"
    html_body = "<h1>你好，欢迎使用 Bookly 书库管理程序！</h1>"

    """ 不使用后台任务，在 fastapi 请求-响应过程中执行该任务，比较耗时 """
    # message = create_message(emails, subject, html_body)
    # await mail.send_message(message)

    """ 使用 FastAPI BackgroundTasks 把耗时任务推进后台执行 """
    # 函数签名中添加该参数："bg_tasks: BackgroundTasks"
    # bg_tasks.add_task(mail.send_message, message)

    """ 使用 Celery Task 把耗时任务推进后台执行 """
    send_email.delay(emails, subject, html_body)

    return {"message": "Email sent successfully"}

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED )
async def create_user(
        user_data: UserCreateModel,
        session: AsyncSession = Depends(get_session)
):
    # 判断用户是否已经存在
    if await user_service.user_exists(email=user_data.email, session=session):
        raise UserAlreadyExists()

    # 创建新用户
    new_user = await user_service.create_user(user_data, session)

    # 发送邮件
    token = create_url_safe_token({"email": user_data.email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/verify/{token}"
    html_body = f"""
    <h1>Verify your Email</h1>
    <p>Please click this <a href="{link}">link</a> to verify your email.</p>
    """
    subject = "Verify Your Email"

    """ 使用 FastAPI BackgroundTasks 把耗时任务推进后台执行 """
    # message = create_message(
    #     [user_data.email],
    #     subject,
    #     html_body
    # )
    # bg_tasks.add_task(mail.send_message, message)         # 函数签名中添加该参数 bg_tasks: BackgroundTasks

    """ 使用 Celery Task 把耗时任务推进后台执行 """
    send_email.delay(user_data.email, subject, html_body)

    return {
        "message": "Account Created Successfully",
        "user": new_user
    }

@auth_router.get("/verify/{token}")
async def verify_user_account(token: str, session: AsyncSession = Depends(get_session)):
    token_data = decode_url_safe_token(token)

    user_email = token_data.get('email')

    if user_email:
        user = await user_service.get_user_by_email(user_email, session)

        # 检查用户是否存在
        if not user:
            raise UserNotFound()

        # 检查用户是否已经验证过了
        if user.is_verified:
            raise AccountAlreadyVerified()

        # 更新用户状态
        await user_service.update_user(user, {"is_verified": True}, session)

        return JSONResponse(
            content={
                "message": "email verified successfully"
            },
            status_code=status.HTTP_200_OK
        )

    # 如果邮箱不存在则报错
    return JSONResponse(
        content={
            "message": "Error occurred during verification"
        },
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
    )

@auth_router.post("/login")
async def login_users(login_data: UserLogin, session: AsyncSession = Depends(get_session)):
    email, password = login_data.email, login_data.password

    # 检查是否存在该用户
    user = await user_service.get_user_by_email(email, session)
    if user is None: raise UserNotFound()

    # 检查密码是否正确
    password_valid = verify_password_hash(password, user.password_hash)
    if not password_valid:
        raise InvalidCredentials()

    # 为用户生成双token
    access_token = create_access_token(
        user_data={
            'email': user.email,
            'user_uid': str(user.uid),
            'role': user.role
        }
    )

    refresh_token = create_access_token(
        user_data={
            'email': user.email,
            'user_uid': str(user.uid)
        },
        refresh=True,
        expire=timedelta(days=Config.REFRESH_TOKEN_EXPIRY)
    )

    return JSONResponse(
        content={
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "email": user.email,
                "uid": str(user.uid)
            }
        }
    )



@auth_router.get("/refresh", dependencies=[user_role_checker])
async def get_new_access_token(token_details: dict = Depends(RefreshTokenBearer())):
    expire_timestamp = token_details['exp']

    # 如果 refresh_token 有效，则为用户生成新的 access_token
    if datetime.fromtimestamp(expire_timestamp) > datetime.now():
        new_access_token = create_access_token(token_details['user'])

        return JSONResponse(content={
            "access_token": new_access_token
        })

    raise InvalidToken()

@auth_router.get("/me", response_model=UserBooksModel, dependencies=[user_role_checker])
async def get_current_user_info(
        user: UserModel = Depends(get_current_user)
):
    return user

@auth_router.get("/logout", dependencies=[user_role_checker])
async def revoke_token(token_details: dict = Depends(AccessTokenBearer())):
    jti = token_details['jti']
    await add_jti_to_blocklist(jti)

    return JSONResponse(
        content={
        'message': "Logged out successfully"
        },
        status_code=status.HTTP_200_OK
    )

@auth_router.post("/password_reset")
async def password_reset(email_data: PasswordResetRequestModel, session: AsyncSession = Depends(get_session)):
    user_email = email_data.email

    # 检查是否存在该用户
    user = await user_service.get_user_by_email(user_email, session)
    if not user:
        raise UserNotFound()

    # 向该用户发送邮件
    token = create_url_safe_token({"email": user_email})
    link = f"http://{Config.DOMAIN}/api/v1/auth/password_reset/{token}"
    html_body = f"""
    <h1>Confirm your Password Reset Request</h1>
    <p>Please click this <a href="{link}">link</a> to reset your password.</p>
    """

    subject = "Reset Your Password"

    """ 使用 Celery Task 把耗时任务推进后台执行 """
    send_email.delay(user_email, subject, html_body)

    return JSONResponse(
        content={
        "message": "Password reset email sent successfully, Please check your email."
        },
        status_code=status.HTTP_200_OK
    )

@auth_router.post("/password_reset/{token}")
async def password_reset_verify(token: str, password_data: PasswordModel, session: AsyncSession = Depends(get_session)):
    if password_data.new_password != password_data.confirm_new_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password is not the same")


    token_data = decode_url_safe_token(token)
    print("token_data:", token_data)

    user_email = token_data.get('email')
    print("user_email:", user_email)

    if user_email:
        user = await user_service.get_user_by_email(user_email, session)

        # 检查用户是否存在
        if not user:
            raise UserNotFound()

        # 更新用户状态
        new_password_hash = generate_password_hash(password_data.confirm_new_password)
        await user_service.update_user(user, {"password_hash": new_password_hash}, session)

        return JSONResponse(
            content={
                "message": "password reset successfully"
            },
            status_code=status.HTTP_200_OK
        )

    return JSONResponse(
        content={
            "message": "Something went wrong, please try it later."
        },
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
    )


