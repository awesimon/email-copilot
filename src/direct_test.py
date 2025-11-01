#!/usr/bin/env python3
"""
直接测试mail_tool.py中的send_email函数
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 直接导入并测试
from tools.mail_tool import send_email, EMAIL_ADDRESS, EMAIL_PASSWORD, SMTP_SERVER, SMTP_PORT

def test_direct():
    print("直接测试mail_tool.py中的send_email函数")
    print(f"EMAIL_ADDRESS: {EMAIL_ADDRESS}")
    print(f"SMTP_SERVER: {SMTP_SERVER}")
    print(f"SMTP_PORT: {SMTP_PORT}")
    print("=" * 50)
    
    result = send_email(
        to_email="492446995@qq.com",
        subject="直接测试邮件",
        body="这是直接调用mail_tool.py中send_email函数的测试。"
    )
    
    print(f"发送结果: {result}")

if __name__ == "__main__":
    test_direct()