from typing import List, Any

from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel.ext.asyncio.session import AsyncSession

from app.auth.utils import decode_token
from app.db.main import get_session
from app.db.redis import is_token_in_blocklist
from .services import UserService
from app.db.models import User
from app.errors import (
    InvalidToken, RevokedToken, AccessTokenRequired, RefreshTokenRequired, PermissionDenied, AccountNotVerified,
)

user_service = UserService()

class TokenBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        creds = await super().__call__(request)

        # print(creds.scheme)         # Bearer
        # print(creds.credentials)    # eyJhbGciOiJIUzI1Ni...

        token = creds.credentials
        if not self.token_valid(token=token):
            raise InvalidToken()

        token_data = decode_token(token)

        # 检查该 token 是否在 redis 中的 jwt 黑名单中
        if await is_token_in_blocklist(jti=token_data['jti']):
            raise RevokedToken()

        # 根据子类自身情况验证这个 token 是否符合它们的需要
        self.verify_token_data(token_data)

        return  token_data

    def token_valid(self, token: str) -> bool:
        token_data = decode_token(token)
        return token_data is not None

    def verify_token_data(self, token_data: dict):
        raise NotImplementedError("Please Override this method in child classes")



class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data['refresh']:
            raise AccessTokenRequired()



class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data['refresh']:
            raise RefreshTokenRequired()



async def get_current_user(
        token_details: dict = Depends(AccessTokenBearer()),
        session: AsyncSession = Depends(get_session)
) -> User:
    email = token_details['user']['email']
    user = await user_service.get_user_by_email(email, session)
    return user



class RoleChecker:
    def __init__(self, allowed_roles: List[str]) -> None:
        self.allowed_roles = allowed_roles

    def __call__(self, user: User = Depends(get_current_user)) -> Any:
        # 检查用户账户是否已经验证
        if not user.is_verified:
            raise AccountNotVerified()

        # 检查用户角色
        if user.role in self.allowed_roles:
            return True

        raise PermissionDenied()
