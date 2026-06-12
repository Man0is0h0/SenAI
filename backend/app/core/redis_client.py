import os
import json
import logging
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv

load_dotenv()
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

logger = logging.getLogger("redis_client")
logging.basicConfig(level=logging.INFO)

# Determine if real Redis connection succeeds, or fallback to mock
try:
    import redis
    redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    redis_client.ping()
    logger.info(f"Connected to Redis database at {REDIS_URL}")
    MOCK_REDIS = False
except Exception as e:
    logger.warning(
        f"Redis connection failed ({e}). Falling back to in-memory Mock Redis client."
    )
    
    class MockRedis:
        def __init__(self):
            self.queues = {}
            self.store = {}

        def ping(self) -> bool:
            return True

        def lpush(self, name: str, *values: str) -> int:
            if name not in self.queues:
                self.queues[name] = []
            for val in values:
                self.queues[name].insert(0, val)
            return len(self.queues[name])

        def rpop(self, name: str) -> Optional[str]:
            if name not in self.queues or not self.queues[name]:
                return None
            return self.queues[name].pop()

        def publish(self, channel: str, message: str) -> int:
            logger.info(f"[Mock Redis Pub/Sub] Published to {channel}: {message}")
            return 1
            
    redis_client = MockRedis()
    MOCK_REDIS = True


def enqueue_job(queue_name: str, payload: dict) -> bool:
    """Pushes a payload dictionary into a Redis-backed queue."""
    try:
        serialized_payload = json.dumps(payload)
        redis_client.lpush(queue_name, serialized_payload)
        return True
    except Exception as err:
        logger.error(f"Failed to enqueue job onto {queue_name}: {err}")
        return False


def dequeue_job(queue_name: str) -> Optional[dict]:
    """Pulls a job payload from a Redis-backed queue."""
    try:
        raw_val = redis_client.rpop(queue_name)
        if raw_val:
            return json.loads(raw_val)
        return None
    except Exception as err:
        logger.error(f"Failed to dequeue job from {queue_name}: {err}")
        return None


def publish_event(channel: str, event_type: str, payload: dict) -> bool:
    """Publishes an event payload on a Redis Pub/Sub channel."""
    try:
        event_wrapper = {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat() if hasattr(datetime, "utcnow") else "",
            "data": payload
        }
        serialized_event = json.dumps(event_wrapper, default=str)
        redis_client.publish(channel, serialized_event)
        return True
    except Exception as err:
        logger.error(f"Failed to publish event {event_type} on {channel}: {err}")
        return False
