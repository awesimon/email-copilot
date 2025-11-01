import asyncio
import email
import aioimaplib
import smtplib
from email.header import decode_header
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta

load_dotenv()
"""
# 邮件配置
EMAIL_ADDRESS=492446995@qq.com
EMAIL_PASSWORD=funfpctmrvhubggd
IMAP_SERVER=imap.qq.com
IMAP_PORT=993
SMTP_SERVER=smtp.qq.com
SMTP_PORT=587
"""


EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
IMAP_SERVER = os.getenv("IMAP_SERVER")
IMAP_PORT = int(os.getenv("IMAP_PORT"))
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT"))

def send_email(to_email: str, subject: str, body: str) -> str:
    """
    Tool: Send an email using SMTP.

    Args:
        to_email (str): recipient email
        subject (str): subject line
        body (str): plain text content (UTF-8)

    Returns:
        str: 'email sent' or error message
    """
    # 验证环境变量是否正确加载
    if not all([EMAIL_ADDRESS, EMAIL_PASSWORD, SMTP_SERVER, SMTP_PORT]):
        return f"❌ 环境变量配置不完整: EMAIL_ADDRESS={EMAIL_ADDRESS}, SMTP_SERVER={SMTP_SERVER}, SMTP_PORT={SMTP_PORT}"
    
    server = None
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = to_email
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain", "utf-8"))

        # 使用STARTTLS方式连接QQ邮箱
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        # 移除调试输出，避免在日志中显示SMTP连接详情
        # server.set_debuglevel(1)  # 注释掉调试输出
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)

        return "email sent ✅"

    except Exception as e:
        # 详细记录异常信息用于调试
        import traceback
        error_details = traceback.format_exc()
        print(f"详细错误信息:\n{error_details}")
        
        if isinstance(e, smtplib.SMTPAuthenticationError):
            return f"❌ SMTP认证失败: {e}"
        elif isinstance(e, smtplib.SMTPRecipientsRefused):
            return f"❌ 收件人被拒绝: {e}"
        elif isinstance(e, smtplib.SMTPServerDisconnected):
            return f"❌ SMTP服务器连接断开: {e}"
        elif isinstance(e, smtplib.SMTPException):
            return f"❌ SMTP错误: {e}"
        else:
            return f"❌ 发送邮件时出现未知错误: {e}"
    finally:
        # 安全地关闭连接
        if server:
            try:
                server.quit()
            except:
                # 忽略关闭连接时的错误
                pass


async def fetch_recent_unread_emails(days: int = 7, limit: int = 5):
    try:
        client = aioimaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        await client.wait_hello_from_server()
        await client.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        await client.select("INBOX")

        # 搜索最近 N 天未读邮件
        since_date = (datetime.now() - timedelta(days=days)).strftime("%d-%b-%Y")
        print(f"Searching for emails since: {since_date}")
        
        # 使用正确的搜索条件：未读且在指定日期之后
        res, data = await client.search(f"UNSEEN SINCE {since_date}")

        if res != "OK" or not data or not data[0]:
            print("No recent unread emails found.")
            await client.logout()
            return []

        mail_ids = data[0].split()
        print(f"Found {len(mail_ids)} unread emails")
        
        # 获取最新的邮件，限制数量
        latest_ids = mail_ids[-limit:] if len(mail_ids) > limit else mail_ids

        results = []

        for num in reversed(latest_ids):
            try:
                # 将bytes转换为字符串
                email_id = num.decode() if isinstance(num, bytes) else str(num)
                print(f"Fetching email {email_id}...")
                
                # 使用BODY.PEEK[]来获取完整邮件而不标记为已读
                res, msg_data = await client.fetch(email_id, '(BODY.PEEK[])')
                
                if res != "OK":
                    print(f"Failed to fetch email {email_id}: {res}")
                    continue

                raw_email = None
                # 解析IMAP响应 - 修复版本
                if msg_data:
                    for i, item in enumerate(msg_data):
                        # 检查bytearray类型（这是邮件内容）
                        if isinstance(item, (bytes, bytearray)) and len(item) > 100:
                            raw_email = bytes(item)  # 转换为bytes
                            print(f"Found email content in item {i}")
                            break
                        elif isinstance(item, tuple) and len(item) >= 2:
                            # 第二个元素通常是邮件内容
                            if isinstance(item[1], (bytes, bytearray)) and len(item[1]) > 50:
                                raw_email = bytes(item[1])
                                print(f"Found email content in tuple item[1]")
                                break

                if raw_email is None:
                    print(f"No valid email content found for {email_id}")
                    continue

                msg = email.message_from_bytes(raw_email)

                # 解析发件人
                from_ = msg.get("From", "Unknown")
                
                # 解析主题
                subject_header = msg.get("Subject", "")
                if subject_header:
                    decoded_subject = decode_header(subject_header)
                    subject = ""
                    for part, encoding in decoded_subject:
                        if isinstance(part, bytes):
                            subject += part.decode(encoding or 'utf-8', errors='ignore')
                        else:
                            subject += str(part)
                else:
                    subject = "No Subject"

                # 提取正文
                body = get_email_body(msg)

                results.append({
                    "from": from_,
                    "subject": subject,
                    "body": body
                })
                print(f"Successfully processed email from: {from_}, subject: {subject[:50]}...")
                
            except Exception as e:
                print(f"Error processing email {num}: {e}")
                continue

        await client.logout()
        return results
        
    except Exception as e:
        print(f"Error connecting to email server: {e}")
        return []

if __name__ == '__main__':
    asyncio.run(fetch_recent_unread_emails())

def get_email_body(msg):
    """
    获取邮件正文内容（优先取纯文本）
    """
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition", ""))
            # 跳过附件
            if "attachment" in content_disposition:
                continue
            if content_type == "text/plain":
                body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                break
            elif content_type == "text/html" and not body:
                # 备用方案：HTML 内容
                html = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                body = html
    else:
        body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
    return body.strip()
if __name__ == '__main__':

    # send_email("492446995@qq.com","hi","hi body")
    async def main():
        emails = await fetch_recent_unread_emails(days=7, limit=3)
        for e in emails:
            print(f"From: {e['from']}")
            print(f"Subject: {e['subject']}")
            print(f"Body: {e['body'][:200]}...\n{'-'*60}\n")

    asyncio.run(main())