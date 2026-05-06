
from redis.asyncio import Redis

from app.config import Config

token_blocklist = Redis.from_url(Config.REDIS_URL)

async def add_jti_to_blocklist(jti: str) -> None:
    """ 将 jwt uid 添加到黑名单 """
    await token_blocklist.set(
        name=jti,
        value="",
        ex=Config.JTI_EXPIRE
    )

async def is_token_in_blocklist(jti: str) -> bool:
    """ 检查指定 jwt 的 uid 是否在黑名单中 """
    jti = await token_blocklist.get(name=jti)
    return jti is not None
