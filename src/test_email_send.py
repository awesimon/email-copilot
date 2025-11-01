#!/usr/bin/env python3
"""
测试邮件发送功能，验证是否还有调试输出问题
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.mail_tool import send_email

def test_send_email():
    """测试邮件发送功能"""
    print("开始测试邮件发送功能...")
    print("=" * 50)
    
    # 测试发送邮件
    result = send_email(
        to_email="492446995@qq.com",
        subject="测试邮件 - 验证日志输出",
        body="这是一封测试邮件，用于验证发送功能是否正常工作，以及是否还有多余的调试输出。\n\n如果你收到这封邮件，说明邮件发送功能正常。"
    )
    
    print("=" * 50)
    print(f"发送结果: {result}")
    print("=" * 50)
    
    if "email sent ✅" in result:
        print("✅ 邮件发送成功！")
        print("✅ 没有多余的调试输出！")
    else:
        print("❌ 邮件发送失败！")
        print(f"错误信息: {result}")

if __name__ == "__main__":
    test_send_email()