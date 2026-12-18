
import logging

# 配置日志系统
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

# 获取 Logger 对象
logger = logging.getLogger(__name__)

logger.debug("调试信息")
logger.info("程序启动")
logger.warning("API 调用速度较慢")
logger.error("API 调用失败")
logger.critical("系统发生严重故障")
