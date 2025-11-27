import zipfile
import os
from server.config import RESULT_DIR, LOG_DIR


def zip_result(task_id):
    """打包测试结果和日志"""
    zip_file = os.path.join(RESULT_DIR, f"{task_id}_result.zip")
    with zipfile.ZipFile(zip_file, "w", zipfile.ZIP_DEFLATED) as zf:
        # 打包报告
        report_file = os.path.join(RESULT_DIR, f"{task_id}_report.html")
        if os.path.exists(report_file):
            zf.write(report_file, os.path.basename(report_file))

        # 打包日志
        log_file = os.path.join(LOG_DIR, f"{task_id}_{time.strftime('%Y%m%d')}.log")
        if os.path.exists(log_file):
            zf.write(log_file, os.path.basename(log_file))
    return zip_file