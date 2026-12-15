
import asyncio
import hashlib

from functools import lru_cache

from fastapi import Depends, HTTPException
from redis import Redis
from redis.exceptions import RedisError

from backend.config import get_settings

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)


RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

local ttl = redis.call('TTL', KEYS[1])

return {count, ttl}
"""


@lru_cache
def get_redis_client():

    settings = get_settings()

    return Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_timeout=5,
        socket_connect_timeout=5
    )


def check_rate_limit(user_id: str):

    settings = get_settings()

    user_hash = hashlib.sha256(
        user_id.encode()
    ).hexdigest()

    key = f"sqlagent:rate-limit:{user_hash}"

    count, ttl = get_redis_client().eval(
        RATE_LIMIT_SCRIPT,
        1,
        key,
        settings.rate_limit_window
    )

    return (
        count <= settings.rate_limit_requests,
        max(1, ttl)
    )


async def enforce_rate_limit(
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    settings = get_settings()

    if not settings.rate_limit_enabled:
        return

    try:

        allowed, retry_after = await asyncio.to_thread(
            check_rate_limit,
            current_user.id
        )

    except RedisError:

        raise HTTPException(
            status_code=503,
            detail="Rate limiting service unavailable"
        )

    if not allowed:

        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later.",
            headers={
                "Retry-After": str(retry_after)
            }
        )
