import os
from pathlib import Path

from dotenv import load_dotenv

# 找到 config.py 同级目录中的 .env
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)

# 将外部配置统一转换为程序需要的类型
# "REPLY_PREFIX"：第一个位置参数，表示环境变量名称。

# "DELAY_SECONDS"：第一个位置参数，表示环境变量名称。
# "1"：第二个位置参数，表示环境变量不存在时使用的默认值。
# 将字符串转换为浮点数。

REPLY_PREFIX = os.getenv("REPLY_PREFIX", "模拟回复")
DELAY_SECONDS = float(os.getenv("DELAY_SECONDS", "1"))
LLM_API_KEY = os.getenv("LLM_API_KEY") or None

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()