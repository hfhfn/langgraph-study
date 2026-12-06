import os
from dotenv import load_dotenv

load_dotenv()

ZHIPU_API_KEY = os.getenv("ZHIPU_API_KEY", "")
ZHIPU_API_BASE = os.getenv("ZHIPU_API_BASE", "https://open.bigmodel.cn/api/paas/v4/")

# 模型名可通过环境变量覆盖
MODEL_NAME = os.getenv("ZHIPU_MODEL", "glm-4.7-flash")
# 主模型限流/超时/5xx 时自动切换的备用模型
FALLBACK_MODEL_NAME = os.getenv("ZHIPU_FALLBACK_MODEL", "glm-4.6")
MODEL_TEMPERATURE = 0.7
MAX_TOKENS = 2048

# 单次请求超时（秒）与 SDK 内部重试次数
# max_retries=0：限流时立即交给备用模型，避免长时间等待
REQUEST_TIMEOUT = 60
MAX_RETRIES = 0
