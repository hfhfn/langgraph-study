import os
from dotenv import load_dotenv

load_dotenv()

ZHIPU_API_KEY = os.getenv("ZHIPU_API_KEY", "")
ZHIPU_API_BASE = os.getenv("ZHIPU_API_BASE", "https://open.bigmodel.cn/api/paas/v4/")

MODEL_NAME = "glm-4.7-flash"
MODEL_TEMPERATURE = 0.7
MAX_TOKENS = 2048
