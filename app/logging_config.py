"""日志配置：同时输出到控制台和 logs/app.log。

小白理解：这里是整个程序的"行车记录仪"，
所有 print 该说的话、所有报错，都从这里统一记下来。
"""

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "app.log")

# 统一格式：时间 | 级别 | 哪个文件哪行 | 消息
FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_configured = False


def setup_logging() -> logging.Logger:
    """配置根日志器。重复调用不会重复挂 handler。"""
    global _configured
    root = logging.getLogger()
    if _configured:
        return root

    root.setLevel(logging.INFO)
    formatter = logging.Formatter(FORMAT, datefmt=DATE_FORMAT)

    # 1. 控制台输出（PyCharm 的 Run 窗口看到的就是这个）
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)

    # 2. 文件输出，单文件最大 5MB，保留 5 个备份（app.log.1、app.log.2 ...）
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    # 把 uvicorn 自带的两个日志器也接到同一套格式上
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        lg = logging.getLogger(name)
        lg.handlers = []
        lg.propagate = True

    _configured = True
    root.info("日志系统已启动，写入文件：%s", LOG_FILE)
    return root
