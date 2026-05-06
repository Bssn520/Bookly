import uuid
from datetime import datetime, timedelta
from typing import Any

from passlib.context import CryptContext
import jwt
import logging
from itsdangerous import URLSafeTimedSerializer

from app.config import Config
from app.errors import UrlSafeTokenDecodeError

passwd_context = CryptContext(
    schemes=['bcrypt']
)

def generate_password_hash(password: str) -> str:
    return passwd_context.hash(password)

def verify_password_hash(password: str, hashed_password: str) -> bool:
    return passwd_context.verify(password, hashed_password)

def create_access_token(user_data: dict, expire: timedelta = None, refresh: bool = False) -> str:
    """ 创建 JWT """
    payload = {}
    payload['user'] = user_data
    payload['exp'] = datetime.now() + (
        expire if expire is not None else timedelta(seconds=Config.JWT_EXPIRE)
    )
    payload['jti'] = str(uuid.uuid4())
    payload['refresh'] = refresh

    token = jwt.encode(
        payload=payload,
        key=Config.JWT_SECRET,
        algorithm=Config.JWT_ALGORITHM
    )

    return token

def decode_token(token: str) -> dict[str, Any] | None:
    """ 解码 JWT """
    try:
        token_data = jwt.decode(
            jwt=token,
            key=Config.JWT_SECRET,
            algorithms=[Config.JWT_ALGORITHM]
        )
        return token_data
    except jwt.PyJWTError as e:
        logging.exception(e)
        return None

def token_valid(token: str) -> bool:
    """ 验证一个令牌是否有效 """
    token_data = decode_token(token)
    return token_data is not None




salt = "email_configuration"
serializer = URLSafeTimedSerializer(
    secret_key=Config.JWT_SECRET,
    salt=salt
)
def create_url_safe_token(data: dict):
    token = serializer.dumps(data)
    return token

def decode_url_safe_token(token: str):
    try:
        token_data = serializer.loads(token)
        return token_data
    except Exception as e:
        logging.exception(e)
        raise UrlSafeTokenDecodeError()

