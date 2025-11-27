import uuid
import time
from threading import Lock

class Task:
    """测试任务模型（线程安全）"""
    task_lock = Lock()  # 多线程锁避免资源竞争

    def __init__(self, case_ids, rounds, target_email, cc_email):
        self.task_id = str(uuid.uuid4())
        self.case_ids = case_ids
        self.rounds = rounds
        self.target_email = target_email
        self.cc_email = cc_email
        self.status = "pending"  # pending/running/finished
        self.progress = 0  # 执行进度（0-100）
        self.current_case = None  # 当前执行的用例ID
        self.current_round = 0  # 当前执行轮次
        self.logs = []  # 全局日志
        self.start_time = None
        self.end_time = None

    def start(self):
        """启动任务"""
        with self.task_lock:
            self.status = "running"
            self.start_time = time.strftime("%Y-%m-%d %H:%M:%S")

    def update_progress(self, progress):
        """更新进度（线程安全）"""
        with self.task_lock:
            self.progress = progress

    def update_current_case(self, case_id):
        """更新当前执行用例（线程安全）"""
        with self.task_lock:
            self.current_case = case_id

    def add_log(self, msg):
        """添加全局日志（线程安全）"""
        with self.task_lock:
            self.logs.append(f"[{self.task_id}] {msg}")

    def finish(self):
        """结束任务"""
        with self.task_lock:
            self.status = "finished"
            self.end_time = time.strftime("%Y-%m-%d %H:%M:%S")