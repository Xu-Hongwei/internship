
import logging

from fastapi import FastAPI, HTTPException

from config import LOG_LEVEL
from models import ChatRequest, ChatResponse
from services.chat import generate_answer
from services.errors import LLMServiceError, LLMTimeoutError


logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)

app = FastAPI()



import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from config import LOG_LEVEL
from models import ChatRequest, ChatResponse
from services.chat import generate_answer
from services.errors import LLMServiceError, LLMTimeoutError


logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)

app = FastAPI()


# 统一处理 LLM 超时
@app.exception_handler(LLMTimeoutError)
async def handle_llm_timeout(
    request: Request,
    exc: LLMTimeoutError,
):
    logger.warning("模型响应超时aaa：%s", request.url.path)

    return JSONResponse(
        status_code=504,
        content={"detail": "模型响应超，请稍后重试"},
    )


# 统一处理其他 LLM 服务异常
@app.exception_handler(LLMServiceError)
async def handle_llm_error(
    request: Request,
    exc: LLMServiceError,
):
    logger.warning("模型服务异常：%s", request.url.path)

    return JSONResponse(
        status_code=503,
        content={"detail": "模型服务暂时不可用"},
    )


# 兜底处理未预期的异常
@app.exception_handler(Exception)
async def handle_unknown_error(
    request: Request,
    exc: Exception,
):
    logger.error(
        "未预期错误：%s",
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误"},
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


# @app.post("/chat", response_model=ChatResponse)
# async def chat(request: ChatRequest) -> ChatResponse:
#     query = request.query.strip()

#     if not query:
#         raise HTTPException(
#             status_code=400,
#             detail="query 不能为空",
#         )

#     answer = await generate_answer(query)

#     return ChatResponse(answer=answer)



@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="query 不能为空",
        )

    try:
        answer = await generate_answer(query)

    except LLMTimeoutError:
        logger.warning("请求失败：模型响应超时")
        raise HTTPException(
            status_code=504,
            detail="模型响应超时，请稍后重试",
        )

    except LLMServiceError:
        logger.warning("请求失败：模型服务不可用")
        raise HTTPException(
            status_code=503,
            detail="模型服务暂时不可用",
        )

    return ChatResponse(answer=answer)


@app.get("/version")
async def version():
    return {"version": "0.1.0"}