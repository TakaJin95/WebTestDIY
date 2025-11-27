import logging
import os
import time
from logging.handlers import MemoryHandler, TimedRotatingFileHandler
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

class Logger:
    def __init__(
        self,
        logger_name="date_logger",
        log_dir="logs",
        backup_count=30,  # 保留30天日志
        buffer_size=1024,  # 内存缓冲大小
        encoding="utf-8"
    ):
        self.logger = logging.getLogger(logger_name)
        self.logger.setLevel(logging.DEBUG)
        self.logger.propagate = False  # 禁止日志向上传播

        # 初始化线程池（确保一定存在）
        self.executor = ThreadPoolExecutor(max_workers=1)

        # 避免重复添加处理器
        if self.logger.handlers:
            return

        # 1. 定义日志格式（包含毫秒，更精确）
        log_format = logging.Formatter(
            "%(asctime)s.%(msecs)03d|%(levelname)s|%(filename)s:%(lineno)d|%(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"  # 日期时间格式
        )

        # 2. 创建日志目录
        os.makedirs(log_dir, exist_ok=True)

        # 3. 日志文件名格式：YYYY-MM-DD_app.log
        # current_date = datetime.now().strftime("%Y-%m-%d")
        # log_file = os.path.join(log_dir, f"{current_date}_app.log")
        current_datetime = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        log_file = os.path.join(log_dir, f"{current_datetime}_{logger_name}.log")

        # 4. 按日期分割的文件处理器（核心）
        # 每天午夜12点生成新文件，旧文件自动添加后缀（如 2025-11-05_app.log.2025-11-05）
        file_handler = TimedRotatingFileHandler(
            filename=log_file,
            when="midnight",  # 每天午夜分割
            interval=1,       # 间隔1天
            backupCount=backup_count,  # 保留30天
            encoding=encoding,
            delay=True,       # 延迟创建文件
            utc=False         # 使用本地时间
        )
        # 自定义备份文件的后缀格式（默认是 .1, .2，改为 .YYYY-MM-DD）
        file_handler.suffix = "%Y-%m-%d"
        file_handler.setFormatter(log_format)
        file_handler.setLevel(logging.INFO)  # 文件只记录INFO及以上

        # 5. 内存缓冲处理器（减少I/O次数）
        memory_handler = MemoryHandler(
            capacity=buffer_size,
            target=file_handler,
            flushLevel=logging.ERROR  # 错误日志立即写入
        )

        # 6. 控制台处理器（调试用）
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(log_format)
        console_handler.setLevel(logging.DEBUG)

        # 添加处理器
        self.logger.addHandler(memory_handler)
        self.logger.addHandler(console_handler)

    def get_logger(self):
        return self.logger

    def async_log(self, level, msg, *args, **kwargs):
        """异步写入日志"""
        def log_func():
            log_method = {
                "debug": self.logger.debug,
                "info": self.logger.info,
                "warning": self.logger.warning,
                "error": self.logger.error,
                "critical": self.logger.critical
            }.get(level)
            if log_method:
                log_method(msg, *args, **kwargs)
        self.executor.submit(log_func)

    def __del__(self):
        """程序退出时确保日志刷入文件"""
        for handler in self.logger.handlers:
            if isinstance(handler, MemoryHandler):
                handler.flush()  # 刷新内存缓冲
        self.executor.shutdown(wait=True)  # 等待异步日志完成

#
# # 全局实例
# logger_instance = Logger(logger_name="ttt")
# logger = logger_instance.get_logger()
# async_logger = logger_instance.async_log


# 测试代码
if __name__ == "__main__":
    logger_instance = Logger(logger_name="ttt")
    logger = logger_instance.get_logger()
    async_logger = logger_instance.async_log
    # 测试同步日志
    start = time.time()
    for i in range(100):
        logger.info(f"同步日志测试 {i}")
    print(f"同步写入耗时：{time.time() - start:.2f} 秒")

    # 测试异步日志
    start = time.time()
    for i in range(100):
        async_logger("info", f"异步日志测试 {i}")
    print(f"异步提交耗时：{time.time() - start:.2f} 秒")

    # 等待异步日志写入完成
    time.sleep(2)