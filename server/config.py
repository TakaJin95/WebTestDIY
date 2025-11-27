import os

# Flask配置
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 9999
SECRET_KEY = os.urandom(24)

# Socket配置
SOCKET_IO_PORT = 5000

# 邮箱配置
SMTP_SERVER = "smtp.163.com"
SMTP_PORT = 465
SMTP_USER = "your_email@163.com"  # 替换为你的邮箱
SMTP_PASS = "your_email_auth_code"  # 替换为邮箱授权码

# 路径配置（调整CASE_ROOT指向core下的test_cases）
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASE_ROOT = os.path.join(PROJECT_ROOT, "test_core", "test_cases")  # 关键调整
RESULT_DIR = os.path.join(os.path.dirname(__file__), "results")
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")

# 创建目录
for dir_path in [CASE_ROOT, RESULT_DIR, LOG_DIR]:
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)