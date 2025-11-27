import os
import sys
from datetime import datetime
from colorama import init, Fore, Back, Style

# 初始化colorama（彩色日志）
init(autoreset=True)


class DebugUtils:
    """调试工具（本地执行/日志输出）"""

    @staticmethod
    def local_exec_log(case_id, msg):
        """本地执行日志（彩色输出）"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        level = msg.split(":")[0] if ":" in msg else "INFO"

        # 日志颜色映射
        color_map = {
            "INFO": Fore.GREEN,
            "ERROR": Fore.RED,
            "WARNING": Fore.YELLOW,
            "断言成功": Fore.BLUE,
            "断言失败": Fore.RED
        }
        color = color_map.get(level, Fore.WHITE)

        print(f"{color}[{timestamp}] [{case_id}] {msg}{Style.RESET_ALL}")

    @staticmethod
    def get_case_path(case_id):
        """获取用例文件路径"""
        from test_core.test_cases.case_config import CASE_LIBRARY
        if case_id not in CASE_LIBRARY:
            raise ValueError(f"用例{case_id}不存在")
        case_module = CASE_LIBRARY[case_id]["module"]
        return os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_cases", f"{case_module}.py")

    @staticmethod
    def run_case_locally(case_id):
        """本地执行单个用例（核心调试入口）"""
        from test_core.runner import CaseRunner
        runner = CaseRunner(case_id)
        runner.set_debug(True)
        result = runner.run()
        print(f"\n{Back.BLUE}{Fore.WHITE}【本地调试结果】{Style.RESET_ALL}")
        print(f"用例ID：{case_id}")
        print(f"执行状态：{result['status']}")
        print(f"执行时间：{result['start_time']} - {result['end_time']}")
        print(f"日志总数：{len(result['log'])}")
        return result