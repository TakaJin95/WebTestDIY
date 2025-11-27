import threading
import time
from server.models.task_model import Task
from test_core.runner import CaseRunner  # 导入core层执行器
from server.utils.log_utils import write_log
from server.utils.zip_utils import zip_result
from server.utils.email_utils import send_report_email
from server.config import RESULT_DIR

# 全局任务池
TASK_POOL = {}


class TaskThread(threading.Thread):
    """测试任务线程"""

    def __init__(self, task):
        super().__init__()
        self.task = task

    def run(self):
        """执行任务"""
        self.task.start()
        total_cases = len(self.task.case_ids) * self.task.rounds
        completed_cases = 0

        # 生成测试报告路径
        report_path = os.path.join(RESULT_DIR, f"{self.task.task_id}_report.html")

        # 多轮次执行用例
        for round_num in range(1, self.task.rounds + 1):
            self.task.current_round = round_num
            self.task.add_log(f"开始执行第{round_num}轮测试")
            write_log(self.task.task_id, f"开始执行第{round_num}轮测试")

            # 执行选中的用例
            for case_id in self.task.case_ids:
                self.task.update_current_case(case_id)
                self.task.add_log(f"开始执行用例：{case_id}")
                write_log(self.task.task_id, f"开始执行用例：{case_id}")

                # 调用core层执行器
                try:
                    runner = CaseRunner(case_id)
                    runner.set_debug(False)  # 服务端执行关闭调试输出
                    result = runner.run()

                    # 更新日志和进度
                    for log_msg in result["log"]:
                        self.task.add_log(log_msg)
                        write_log(self.task.task_id, log_msg)

                    completed_cases += 1
                    progress = int((completed_cases / total_cases) * 100)
                    self.task.update_progress(progress)

                    self.task.add_log(f"完成执行用例：{case_id}（状态：{result['status']}）")
                    write_log(self.task.task_id, f"完成执行用例：{case_id}（状态：{result['status']}）")
                except Exception as e:
                    error_msg = f"用例{case_id}执行失败：{str(e)}"
                    self.task.add_log(error_msg)
                    write_log(self.task.task_id, error_msg)
                    completed_cases += 1
                    self.task.update_progress(int((completed_cases / total_cases) * 100))

        # 生成报告文件
        self._generate_report(report_path)

        # 打包结果
        zip_path = zip_result(self.task.task_id)

        # 发送邮件
        email_status, email_msg = send_report_email(
            self.task.target_email,
            self.task.cc_email,
            report_path,
            zip_path
        )
        self.task.add_log(email_msg)
        write_log(self.task.task_id, email_msg)

        # 完成任务
        self.task.finish()
        self.task.update_progress(100)

    def _generate_report(self, report_path):
        """生成HTML测试报告"""
        report_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>测试报告 - {self.task.task_id}</title>
        </head>
        <body>
            <h1>测试执行报告</h1>
            <p>任务ID：{self.task.task_id}</p>
            <p>执行时间：{self.task.start_time} - {self.task.end_time}</p>
            <p>执行轮次：{self.task.rounds}</p>
            <p>选中用例：{','.join(self.task.case_ids)}</p>
            <p>接收邮箱：{self.task.target_email}</p>
            <p>抄送邮箱：{self.task.cc_email if self.task.cc_email else '无'}</p>
            <h2>执行日志</h2>
            <pre>{chr(10).join(self.task.logs)}</pre>
        </body>
        </html>
        """
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)


def create_task(case_ids, rounds, target_email, cc_email):
    """创建测试任务"""
    task = Task(case_ids, rounds, target_email, cc_email)
    TASK_POOL[task.task_id] = task
    # 启动任务线程
    task_thread = TaskThread(task)
    task_thread.daemon = True
    task_thread.start()
    return task.task_id


def get_task(task_id):
    """获取任务信息"""
    return TASK_POOL.get(task_id)