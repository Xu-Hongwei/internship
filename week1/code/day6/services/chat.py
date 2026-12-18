
import asyncio
import logging

from config import REPLY_PREFIX, DELAY_SECONDS
from services.errors import LLMServiceError, LLMTimeoutError


logger = logging.getLogger(__name__)


async def generate_answer(query: str) -> str:
    logger.info("开始调用 LLM Service")

    try:
        # 仅用于模拟 LLM 超时
        if query == "timeout-demo":
            raise TimeoutError("模拟底层网络超时")

        # 仅用于模拟 LLM 连接失败
        if query == "error-demo":
            raise ConnectionError("模拟模型服务连接失败")

        if query == "value-error-demo":
            raise ValueError("模拟内部参数错误")

        # 正常生成回答
        await asyncio.sleep(DELAY_SECONDS)

        answer = f"{REPLY_PREFIX}：{query}"

        logger.info("LLM 调用成功")
        return answer

    except TimeoutError as e:
        logger.exception("LLM 调用超时")
        raise LLMTimeoutError("模型响应超时") from e

    except ConnectionError as e:
        logger.exception("LLM 连接失败")
        raise LLMServiceError("模型服务暂时不可用") from e
