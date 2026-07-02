"""邮件模块 - 通过 SMTP 发送 HTML 邮件"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from typing import List


def send_weather_email(
    smtp_host: str,
    smtp_port: int,
    sender_email: str,
    sender_password: str,
    recipients: List[str],
    html_content: str,
    subject: str = "明日天气预报与出行建议",
) -> bool:
    """
    发送天气通知邮件

    返回 True 表示发送成功，False 表示失败
    """
    try:
        # 构建邮件
        msg = MIMEMultipart("alternative")
        msg["From"] = f"Weather Mailer <{sender_email}>"
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = Header(subject, "utf-8")

        # 添加 HTML 内容
        msg.attach(MIMEText(html_content, "html", "utf-8"))

        # 连接 SMTP 服务器并发送
        print(f"📧 正在连接 SMTP: {smtp_host}:{smtp_port}...")

        if smtp_port == 465:
            # SSL 连接
            server = smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15)
        else:
            # STARTTLS 连接
            server = smtplib.SMTP(smtp_host, smtp_port, timeout=15)
            server.starttls()

        server.login(sender_email, sender_password)

        # 发送给所有收件人
        server.sendmail(sender_email, recipients, msg.as_string())
        server.quit()

        print(f"✅ 邮件发送成功！收件人: {len(recipients)} 人")
        return True

    except smtplib.SMTPAuthenticationError:
        print("❌ SMTP 认证失败，请检查邮箱地址和授权码是否正确。")
        return False
    except smtplib.SMTPException as e:
        print(f"❌ SMTP 发送失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 邮件发送出错: {e}")
        return False