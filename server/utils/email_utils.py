import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import os
from server.config import SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS

def send_report_email(target_email, cc_email, report_path, zip_path):
    """发送测试报告邮件（带附件）"""
    # 构建邮件
    msg = MIMEMultipart()
    msg["From"] = SMTP_USER
    msg["To"] = target_email
    msg["Cc"] = cc_email if cc_email else ""
    msg["Subject"] = "测试工具执行报告"

    # 邮件正文
    content = f"""
    <h3>测试执行完成</h3>
    <p>测试报告已生成，附件包含详细报告和日志压缩包</p>
    <p>接收人：{target_email}</p>
    <p>抄送人：{cc_email if cc_email else "无"}</p>
    """
    msg.attach(MIMEText(content, "html", "utf-8"))

    # 添加报告附件
    if os.path.exists(report_path):
        with open(report_path, "rb") as f:
            report_attach = MIMEApplication(f.read())
            report_attach.add_header("Content-Disposition", "attachment", filename="test_report.html")
            msg.attach(report_attach)

    # 添加压缩包附件
    if os.path.exists(zip_path):
        with open(zip_path, "rb") as f:
            zip_attach = MIMEApplication(f.read())
            zip_attach.add_header("Content-Disposition", "attachment", filename="test_result.zip")
            msg.attach(zip_attach)

    # 发送邮件
    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(
                SMTP_USER,
                target_email.split(",") + (cc_email.split(",") if cc_email else []),
                msg.as_string()
            )
        return True, "邮件发送成功"
    except Exception as e:
        return False, f"邮件发送失败：{str(e)}"