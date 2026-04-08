import asyncio
import logging
from functools import wraps

logger = logging.getLogger("Jarvis.Retry")

def with_retry(max_retries: int = 3, initial_delay: float = 1.0, backoff_factor: float = 2.0):
    """
    Asynchronous decorator for implementing exponential backoff retries.
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            delay = initial_delay
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        logger.error(f"Function {func.__name__} failed after {max_retries} attempts: {e}")
                        raise e
                    
                    logger.warning(f"Fault in {func.__name__} (Attempt {attempt + 1}/{max_retries}). Retrying in {delay}s: {e}")
                    await asyncio.sleep(delay)
                    delay *= backoff_factor
        return wrapper
    return decorator
