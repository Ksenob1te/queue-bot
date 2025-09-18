from ..env_config import env
from redis.asyncio import Redis
from typing import Optional

class RedisRepository:
    def __init__(self, redis: Redis):
        self.redis = redis

    async def _get_by_key(self, key: str) -> dict | None:
        response = await self.redis.hgetall(key)
        if not response:
            return None
        return {k.decode() if isinstance(k, bytes) else k: v.decode() if isinstance(v, bytes) else v for k, v in response.items()}

    async def get_user_by_id(self, user_id: int) -> dict | None:
        hash_value = f"user-{user_id}"
        return await self._get_by_key(hash_value)

    async def upsert_user(self, user_id: int, username: Optional[str], first_name: Optional[str], last_name: Optional[str]) -> None:
        hash_value = f"user-{user_id}"
        user_data = {
            "user_id": str(user_id),
            "username": username or "",
            "first_name": first_name or "",
            "last_name": last_name or ""
        }
        await self.redis.hset(hash_value, mapping=user_data)

    async def get_queue_msg_id(self, channel_id: int) -> Optional[int]:
        queue_key = f"queue-msg-{channel_id}"
        msg_id = await self.redis.hget(queue_key, "msg_id")
        if msg_id is not None:
            return int(msg_id)
        return None

    async def set_queue_msg_id(self, channel_id: int, msg_id: int) -> None:
        queue_key = f"queue-msg-{channel_id}"
        await self.redis.hset(queue_key, "msg_id", str(msg_id))

    async def add_user_to_queue(self, channel_id: int, user_id: int) -> int:
        queue_key = f"queue-{channel_id}"
        return await self.redis.rpush(queue_key, user_id)

    async def pop_user_from_queue(self, channel_id: int, user_id: Optional[int] = None) -> Optional[int]:
        queue_key = f"queue-{channel_id}"
        if user_id is not None:
            removed_count = await self.redis.lrem(queue_key, 0, str(user_id))
            if removed_count > 0:
                return int(user_id)
        else:
            user_id = await self.redis.lpop(queue_key)
            if user_id is not None:
                return int(user_id)
        return None

    async def get_whole_queue(self, channel_id: int) -> list[int]:
        queue_key = f"queue-{channel_id}"
        user_ids = await self.redis.lrange(queue_key, 0, -1)
        return [int(user_id) for user_id in user_ids]

    async def get_queue_length(self, channel_id: int) -> int:
        queue_key = f"queue-{channel_id}"
        return await self.redis.llen(queue_key)

    async def get_top_queue(self, channel_id: int, count: int = 1) -> list[int]:
        queue_key = f"queue-{channel_id}"
        user_ids = await self.redis.lrange(queue_key, 0, count - 1)
        return [int(user_id) for user_id in user_ids]

    async def clear_queue(self, channel_id: int) -> None:
        queue_key = f"queue-{channel_id}"
        await self.redis.delete(queue_key)
