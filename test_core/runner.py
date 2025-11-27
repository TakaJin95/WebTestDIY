import time
import importlib
import sys
from test_core.utils.debug_utils import DebugUtils
from test_core.test_cases.case_config import CASE_LIBRARY
from server.config import CASE_ROOT

# 将用例目录加入Python路径
if CASE_ROOT not in sys.path:
    sys.path.append(CASE_ROOT)


class CaseRunner:
    """用例执行器（统一执行入口，兼容服务端/本地）"""

    def __init__(self, case_id):
        self.case_id = case_id
        self.case_info = CASE_LIBRARY.get(case_id)
        if not self.case_info:
            raise ValueError(f"用例{case_id}不存在")

        # 用例状态和日志
        self.status = "pending"
        self.log = []
        self.start_time = None
        self.end_time = None
        self.debug = False  # 调试模式开关

    def set_debug(self, debug):
        """设置调试模式"""
        self.debug = debug

    def _load_case(self):
        """动态加载用例类"""
        module = importlib.import_module(self.case_info["module"])
        case_class = getattr(module, self.case_info["class"])
        return case_class(self.case_id)

    def run(self):
        """统一执行入口"""
        self.start_time = time.strftime("%Y-%m-%d %H:%M:%S")
        self.status = "running"
        self.add_log(f"开始执行用例：{self.case_info['name']}")

        try:
            # 加载并执行用例
            case = self._load_case()
            case_result = case.execute(self)  # 执行用例逻辑

            # 更新状态
            self.status = "passed" if case_result["success"] else "failed"
            self.add_log(f"用例执行完成：{self.status}")

        except Exception as e:
            self.status = "failed"
            self.add_log(f"用例执行异常：{str(e)}")

        self.end_time = time.strftime("%Y-%m-%d %H:%M:%S")
        return {
            "case_id": self.case_id,
            "status": self.status,
            "log": self.log,
            "start_time": self.start_time,
            "end_time": self.end_time
        }

    def add_log(self, msg):
        """添加日志（调试模式下本地打印）"""
        log_msg = f"{msg}"
        self.log.append(log_msg)
        if self.debug:
            DebugUtils.local_exec_log(self.case_id, log_msg)