#!/usr/bin/env python3
"""
邮件服务配置文件
"""

import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class EmailServiceConfig:
    """邮件服务配置类"""
    
    # 定时任务配置
    check_interval_minutes: int = 10  # 检查邮件间隔（分钟）
    max_emails_per_check: int = 10    # 每次检查的最大邮件数量
    
    # 邮件过滤配置
    days_to_check: int = 1            # 检查最近几天的邮件
    skip_spam: bool = True            # 是否跳过垃圾邮件
    
    # 日志配置
    log_level: str = "INFO"           # 日志级别
    log_file: str = "email_service.log"  # 日志文件名
    
    # 服务配置
    auto_mark_read: bool = True       # 处理后自动标记为已读
    user_interaction_timeout: int = 300  # 用户交互超时时间（秒）
    
    # 邮件处理配置
    enable_auto_reply: bool = True    # 是否启用自动回复
    require_user_confirmation: bool = True  # 是否需要用户确认
    
    @classmethod
    def from_env(cls) -> 'EmailServiceConfig':
        """从环境变量创建配置"""
        return cls(
            check_interval_minutes=int(os.getenv('EMAIL_CHECK_INTERVAL', '10')),
            max_emails_per_check=int(os.getenv('MAX_EMAILS_PER_CHECK', '10')),
            days_to_check=int(os.getenv('DAYS_TO_CHECK', '1')),
            skip_spam=os.getenv('SKIP_SPAM', 'true').lower() == 'true',
            log_level=os.getenv('LOG_LEVEL', 'INFO'),
            log_file=os.getenv('LOG_FILE', 'email_service.log'),
            auto_mark_read=os.getenv('AUTO_MARK_READ', 'true').lower() == 'true',
            user_interaction_timeout=int(os.getenv('USER_TIMEOUT', '300')),
            enable_auto_reply=os.getenv('ENABLE_AUTO_REPLY', 'true').lower() == 'true',
            require_user_confirmation=os.getenv('REQUIRE_CONFIRMATION', 'true').lower() == 'true'
        )
    
    def validate(self) -> bool:
        """验证配置是否有效"""
        if self.check_interval_minutes <= 0:
            raise ValueError("检查间隔必须大于0分钟")
        
        if self.max_emails_per_check <= 0:
            raise ValueError("每次检查的邮件数量必须大于0")
        
        if self.days_to_check <= 0:
            raise ValueError("检查天数必须大于0")
        
        if self.user_interaction_timeout <= 0:
            raise ValueError("用户交互超时时间必须大于0秒")
        
        return True