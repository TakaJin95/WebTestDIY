import os
import time
from server.config import LOG_DIR

def write_log(task_id, content):
    """写入日志文件"""
    log_file = os.path.join(LOG_DIR, f"{task_id}_{time.strftime('%Y%m%d')}.log")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {content}\n")

def get_log(task_id):
    """读取日志文件"""
    log_file = os.path.join(LOG_DIR, f"{task_id}_{time.strftime('%Y%m%d')}.log")
    if os.path.exists(log_file):
        with open(log_file, "r", encoding="utf-8") as f:
            return f.read()
    return ""