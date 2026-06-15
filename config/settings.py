# -*- coding: utf-8 -*-
import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 测试环境 URL
BASE_URL = "http://localhost"  # 如果端口不是80，改成 http://localhost:端口号

# 浏览器设置
DEFAULT_BROWSER = "chrome"  # chrome / firefox
HEADLESS_MODE = False  # 是否无头模式

# 等待超时时间（秒）
IMPLICIT_WAIT = 10
EXPLICIT_WAIT = 10

# 测试数据路径
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORT_DIR = os.path.join(BASE_DIR, "reports")
LOG_DIR = os.path.join(BASE_DIR, "logs")
SCREENSHOT_DIR = os.path.join(REPORT_DIR, "screenshots")

# 确保目录存在
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)