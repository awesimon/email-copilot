#!/usr/bin/env python3
"""
简单的邮件发送测试
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT"))

def simple_send_test():
    try:
        # 创建邮件
        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = "492446995@qq.com"
        msg["Subject"] = "简单测试邮件"
        
        body = "这是一个简单的测试邮件，用于验证SMTP发送功能。"
        msg.attach(MIMEText(body, "plain", "utf-8"))
        
        # 发送邮件
        print("开始连接SMTP服务器...")
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        print("连接成功，开始STARTTLS...")
        server.starttls()
        print("STARTTLS成功，开始登录...")
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        print("登录成功，开始发送邮件...")
        server.sendmail(EMAIL_ADDRESS, "492446995@qq.com", msg.as_string())
        print("邮件发送成功！")
        server.quit()
        
        return "✅ 邮件发送成功"
        
    except Exception as e:
        print(f"发送失败: {e}")
        return f"❌ 发送失败: {e}"

if __name__ == "__main__":
    result = simple_send_test()
    print(f"最终结果: {result}")