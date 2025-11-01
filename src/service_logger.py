#!/usr/bin/env python3
"""
邮件服务日志记录模块
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

class ServiceLogger:
    """邮件服务日志记录器"""
    
    def __init__(self, name: str = "EmailService", log_file: Optional[str] = None, level: str = "INFO"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        
        # 清除现有的处理器
        self.logger.handlers.clear()
        
        # 创建格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # 文件处理器（如果指定了日志文件）
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def info(self, message: str, **kwargs):
        """记录信息日志"""
        self.logger.info(self._format_message(message, **kwargs))
    
    def warning(self, message: str, **kwargs):
        """记录警告日志"""
        self.logger.warning(self._format_message(message, **kwargs))
    
    def error(self, message: str, error: Optional[Exception] = None, **kwargs):
        """记录错误日志"""
        formatted_message = self._format_message(message, **kwargs)
        if error:
            formatted_message += f" - 错误详情: {str(error)}"
        self.logger.error(formatted_message)
    
    def debug(self, message: str, **kwargs):
        """记录调试日志"""
        self.logger.debug(self._format_message(message, **kwargs))
    
    def _format_message(self, message: str, **kwargs) -> str:
        """格式化日志消息"""
        if kwargs:
            context = " | ".join([f"{k}={v}" for k, v in kwargs.items()])
            return f"{message} | {context}"
        return message
    
    def log_email_processing(self, email_id: str, action: str, status: str = "开始", **kwargs):
        """记录邮件处理日志"""
        self.info(f"邮件处理 - {action}", 
                 email_id=email_id, 
                 status=status, 
                 **kwargs)
    
    def log_service_event(self, event: str, **kwargs):
        """记录服务事件日志"""
        self.info(f"服务事件 - {event}", **kwargs)
    
    def log_error_with_context(self, error: Exception, context: str, **kwargs):
        """记录带上下文的错误日志"""
        self.error(f"错误发生在: {context}", error=error, **kwargs)