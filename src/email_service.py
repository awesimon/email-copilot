#!/usr/bin/env python3
"""
邮件监听服务
持续监听未读邮件并自动处理
"""

import asyncio
import signal
import sys
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path

# 添加src目录到路径
sys.path.append(str(Path(__file__).parent))

from tools.mail_tool import fetch_recent_unread_emails, send_email
from agents.classifier_agent import get_classifier_agent
from agents.mail_writer_agent import get_mail_writer_agent
from agents.mail_sender_agent import get_mail_sender_agent
from agents.user_reply_agent import get_user_reply_agent
from service_config import EmailServiceConfig
from service_logger import ServiceLogger
from autogen_agentchat.teams import Swarm, SelectorGroupChat
from autogen_agentchat.conditions import FunctionCallTermination
from autogen_agentchat.messages import HandoffMessage, TextMessage
from autogen_agentchat.ui import Console
from llm.model_client import model_client

class EmailService:
    """邮件监听和处理服务"""
    
    def __init__(self, config: Optional[EmailServiceConfig] = None):
        """初始化邮件服务"""
        self.config = config or EmailServiceConfig.from_env()
        self.config.validate()
        
        # 初始化日志记录器
        self.logger = ServiceLogger(
            name="EmailService",
            log_file=self.config.log_file,
            level=self.config.log_level
        )
        
        # 服务状态
        self.is_running = False
        self.processed_emails = set()  # 已处理的邮件ID集合
        
        # 初始化代理
        self._initialize_agents()
        
        # 创建团队
        self.team = self._create_team()
        
        # 设置信号处理器
        self._setup_signal_handlers()
        
        self.logger.log_service_event("服务初始化完成", config=str(self.config))
    
    def _initialize_agents(self):
        """初始化所有代理"""
        try:
            self.mail_classifier = get_classifier_agent()
            self.mail_writer = get_mail_writer_agent()
            self.mail_sender = get_mail_sender_agent()
            self.user_interaction = get_user_reply_agent()
            
            self.logger.log_service_event("代理初始化完成")
        except Exception as e:
            self.logger.log_error_with_context(e, "代理初始化")
            raise
    
    def _setup_signal_handlers(self):
        """设置信号处理器，用于优雅关闭服务"""
        def signal_handler(signum, frame):
            self.logger.log_service_event("收到停止信号", signal=signum)
            self.stop()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def _create_team(self):
        """创建Agent团队"""
        participants = [
            self.mail_classifier,
            self.mail_writer,
            self.mail_sender,
            self.user_interaction
        ]
        
        selector_prompt = """
        你是一个邮件处理工作流程的选择器。根据当前的对话历史和参与者，选择下一个应该发言的agent。

        工作流程规则：
        1. 首先使用 MailClassifierAgent 对邮件进行分类
        2. 如果邮件需要回复，等待用户提供回复指令
        3. 使用 MailWriterAgent 根据用户指令生成回复邮件
        4. 使用 MailSenderAgent 发送邮件
        5. 完成后结束流程

        参与者: {participants}
        对话历史: {history}

        请选择下一个应该发言的agent名称。
        """
        
        # 设置终止条件：当send_email函数被调用时结束
        termination = FunctionCallTermination("send_email")
        
        return SelectorGroupChat(
            participants=participants,
            model_client=model_client,
            selector_prompt=selector_prompt,
            termination_condition=termination
        )
    
    async def mark_email_as_read(self, email_id: str) -> bool:
        """
        标记邮件为已读
        
        Args:
            email_id: 邮件ID
            
        Returns:
            bool: 是否成功标记
        """
        try:
            from tools.mail_tool import EMAIL_ADDRESS, EMAIL_PASSWORD, IMAP_SERVER, IMAP_PORT
            
            client = aioimaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
            await client.wait_hello_from_server()
            await client.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            await client.select("INBOX")
            
            # 标记为已读
            await client.store(email_id, '+FLAGS', '\\Seen')
            await client.logout()
            
            logger.info(f"邮件 {email_id} 已标记为已读")
            return True
            
        except Exception as e:
            logger.error(f"标记邮件 {email_id} 为已读失败: {e}")
            return False
    
    async def process_email(self, email_data: Dict[str, Any]) -> bool:
        """
        处理单个邮件
        
        Args:
            email_data: 邮件数据字典
            
        Returns:
            bool: 处理是否成功
        """
        email_id = email_data.get('id', 'unknown')
        
        try:
            self.logger.log_email_processing(email_id, "开始处理邮件")
            
            # 检查是否已处理过
            if email_id in self.processed_emails:
                self.logger.log_email_processing(email_id, "跳过已处理邮件")
                return True
            
            # 构建邮件内容消息
            email_content = f"""
发件人: {email_data.get('from', 'Unknown')}
主题: {email_data.get('subject', 'No Subject')}
内容: {email_data.get('body', 'No Content')}
"""
            
            # 使用团队处理邮件
            task = f"请处理以下邮件：\n{email_content}"
            
            try:
                result = await self.team.run(task=task)
                self.logger.log_email_processing(email_id, "邮件处理完成", 
                                               messages_count=len(result.messages))
            except Exception as e:
                self.logger.log_error_with_context(e, f"团队处理邮件失败", email_id=email_id)
                return False
            
            # 标记邮件为已读
            if self.config.auto_mark_read:
                await self.mark_email_as_read(email_id)
                self.logger.log_email_processing(email_id, "邮件标记为已读")
            
            # 记录已处理
            self.processed_emails.add(email_id)
            self.logger.log_email_processing(email_id, "邮件处理完成")
            
            return True
            
        except Exception as e:
            self.logger.log_error_with_context(e, f"处理邮件失败", email_id=email_id)
            return False
    
    async def _get_user_instruction(self, email_data: Dict[str, Any]) -> Optional[str]:
        """
        获取用户回复指令
        
        Args:
            email_data: 邮件数据
            
        Returns:
            str: 用户指令，如果用户取消则返回None
        """
        try:
            print(f"\n📧 收到新邮件需要回复:")
            print(f"发件人: {email_data.get('from', 'Unknown')}")
            print(f"主题: {email_data.get('subject', 'No Subject')}")
            print(f"内容: {email_data.get('body', 'No Content')}")
            print("-" * 50)
            
            # 设置超时
            import asyncio
            
            def get_input():
                return input("请输入回复指令 (输入 'skip' 跳过此邮件): ")
            
            try:
                # 在实际部署中，这里可以替换为Web界面或API调用
                user_instruction = await asyncio.wait_for(
                    asyncio.get_event_loop().run_in_executor(None, get_input),
                    timeout=self.config.user_interaction_timeout
                )
                
                if user_instruction.lower() == 'skip':
                    return None
                
                # 处理Unicode编码问题
                try:
                    user_instruction = user_instruction.encode('utf-8', errors='ignore').decode('utf-8')
                except UnicodeError:
                    user_instruction = user_instruction.encode('ascii', errors='ignore').decode('ascii')
                
                return user_instruction
                
            except asyncio.TimeoutError:
                self.logger.warning("用户输入超时，跳过此邮件")
                return None
                
        except Exception as e:
            self.logger.log_error_with_context(e, "获取用户指令")
            return None
    
    async def check_and_process_emails(self):
        """检查并处理未读邮件"""
        try:
            self.logger.log_service_event("开始检查未读邮件")
            
            # 获取最近的未读邮件
            unread_emails = await fetch_recent_unread_emails(
                days=self.config.days_to_check,
                limit=self.config.max_emails_per_check
            )
            
            if not unread_emails:
                self.logger.log_service_event("没有新的未读邮件")
                return
            
            self.logger.log_service_event(f"发现 {len(unread_emails)} 封未读邮件")
            
            # 限制处理数量
            emails_to_process = unread_emails[:self.config.max_emails_per_check]
            
            # 处理每封邮件
            for email_data in emails_to_process:
                if not self.is_running:
                    break
                
                success = await self.process_email(email_data)
                if success:
                    self.logger.log_service_event("邮件处理成功", 
                                                email_id=email_data.get('id', 'unknown'))
                else:
                    self.logger.log_service_event("邮件处理失败", 
                                                email_id=email_data.get('id', 'unknown'))
                
                # 短暂延迟，避免过于频繁的处理
                await asyncio.sleep(1)
            
        except Exception as e:
            self.logger.log_error_with_context(e, "检查和处理邮件")
    
    async def start(self):
        """启动邮件监听服务"""
        if self.is_running:
            self.logger.warning("服务已在运行中")
            return
        
        self.is_running = True
        self.logger.log_service_event("邮件监听服务启动", 
                                    interval=f"{self.config.check_interval_minutes}分钟")
        
        try:
            while self.is_running:
                await self.check_and_process_emails()
                
                # 等待下次检查
                if self.is_running:
                    await asyncio.sleep(self.config.check_interval_minutes * 60)
                    
        except Exception as e:
            self.logger.log_error_with_context(e, "服务运行")
        finally:
            self.logger.log_service_event("邮件监听服务停止")
    
    def stop(self):
        """停止邮件监听服务"""
        self.is_running = False
        self.logger.log_service_event("收到停止指令")
    
    async def run_once(self):
        """运行一次邮件检查（用于测试）"""
        self.logger.log_service_event("执行单次邮件检查")
        await self.check_and_process_emails()

async def main():
    """主函数"""
    # 创建邮件服务实例
    service = EmailService()
    
    try:
        await service.start()
    except KeyboardInterrupt:
        service.logger.log_service_event("程序被用户中断")
    except Exception as e:
        service.logger.log_error_with_context(e, "程序运行错误")

if __name__ == "__main__":
    print("🚀 启动邮件监听服务...")
    print("按 Ctrl+C 停止服务")
    asyncio.run(main())