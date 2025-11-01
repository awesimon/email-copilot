#!/usr/bin/env python3
"""
详细的SMTP连接调试脚本
"""

import smtplib
import os
from dotenv import load_dotenv

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT"))

def test_smtp_connection():
    print(f"测试SMTP连接...")
    print(f"服务器: {SMTP_SERVER}")
    print(f"端口: {SMTP_PORT}")
    print(f"邮箱: {EMAIL_ADDRESS}")
    print("=" * 50)
    
    # 测试1: 基本连接
    print("测试1: 基本SMTP连接")
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        print("✅ SMTP连接成功")
        server.quit()
    except Exception as e:
        print(f"❌ SMTP连接失败: {e}")
        return
    
    # 测试2: STARTTLS
    print("\n测试2: STARTTLS加密")
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        print("✅ STARTTLS成功")
        server.quit()
    except Exception as e:
        print(f"❌ STARTTLS失败: {e}")
    
    # 测试3: 登录认证
    print("\n测试3: 登录认证")
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        print("✅ 登录认证成功")
        server.quit()
    except Exception as e:
        print(f"❌ 登录认证失败: {e}")
    
    # 测试4: SSL连接 (端口465)
    print("\n测试4: SSL连接 (端口465)")
    try:
        server = smtplib.SMTP_SSL(SMTP_SERVER, 465)
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        print("✅ SSL连接和认证成功")
        server.quit()
    except Exception as e:
        print(f"❌ SSL连接失败: {e}")
    
    # 测试5: 详细调试信息
    print("\n测试5: 详细调试信息")
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.set_debuglevel(1)  # 启用调试输出
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        print("✅ 详细调试连接成功")
        server.quit()
    except Exception as e:
        print(f"❌ 详细调试连接失败: {e}")

if __name__ == "__main__":
    test_smtp_connection()