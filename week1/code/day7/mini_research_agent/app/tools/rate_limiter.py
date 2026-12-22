import asyncio
from time import perf_counter

import httpx


class ArxivRateLimiter:

    def __init__(self) -> None:

        # 同一时间只允许一个请求执行
        self._lock = asyncio.Lock()

        # 请求完成后的最小等待间隔
        self._interval = 3.0

        # 下一次语序发送请求的时间
        self._next_allowed: float | None = None

    async def get(
            self,
            client: httpx.AsyncClient,
            url: str,
            params: dict[str, str | int]
    ) -> httpx.Response:

        async with self._lock:

            # 检查是否需要等待
            if self._next_allowed is not None:

                wait = self._next_allowed - perf_counter()

                while wait > 0:
                    await asyncio.sleep(wait)
                    wait = self._next_allowed - perf_counter()

            try:
                # 发送异步 http 请求
                return await client.get(
                    url,
                    params=params,
                    follow_redirects=False
                )

            finally:
                # 更新下一次允许请求的时间
                self._next_allowed = (
                    perf_counter() + self._interval
                )