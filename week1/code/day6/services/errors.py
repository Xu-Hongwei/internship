
# LLM 业务异常基类
class LLMServiceError(Exception):
    pass


# LLM 请求超时异常
class LLMTimeoutError(LLMServiceError):
    pass
