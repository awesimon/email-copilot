#!/usr/bin/env python3
"""
邮件监听服务启动脚本
"""

import asyncio
import argparse
import sys
from pathlib import Path

# 添加src目录到路径
sys.path.append(str(Path(__file__).parent / "src"))

from src.email_service import EmailService
from src.service_config import EmailServiceConfig

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="邮件监听服务")
    
    parser.add_argument(
        "--interval", 
        type=int, 
        default=10,
        help="检查邮件间隔（分钟），默认10分钟"
    )
    
    parser.add_argument(
        "--max-emails", 
        type=int, 
        default=10,
        help="每次检查的最大邮件数量，默认10封"
    )
    
    parser.add_argument(
        "--log-level", 
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="日志级别，默认INFO"
    )
    
    parser.add_argument(
        "--log-file", 
        type=str,
        default="email_service.log",
        help="日志文件路径，默认email_service.log"
    )
    
    parser.add_argument(
        "--run-once", 
        action="store_true",
        help="只运行一次检查，不持续监听"
    )
    
    parser.add_argument(
        "--no-auto-read", 
        action="store_true",
        help="处理后不自动标记邮件为已读"
    )
    
    return parser.parse_args()

async def main():
    """主函数"""
    args = parse_arguments()
    
    # 创建配置
    config = EmailServiceConfig(
        check_interval_minutes=args.interval,
        max_emails_per_check=args.max_emails,
        log_level=args.log_level,
        log_file=args.log_file,
        auto_mark_read=not args.no_auto_read
    )
    
    # 创建服务实例
    service = EmailService(config)
    
    try:
        if args.run_once:
            # 只运行一次
            service.logger.log_service_event("执行单次邮件检查模式")
            await service.run_once()
        else:
            # 持续运行
            service.logger.log_service_event("启动持续监听模式")
            await service.start()
            
    except KeyboardInterrupt:
        service.logger.log_service_event("收到中断信号，正在停止服务")
        service.stop()
    except Exception as e:
        service.logger.log_error_with_context(e, "服务运行错误")
        sys.exit(1)

if __name__ == "__main__":
    print("🚀 启动邮件监听服务...")
    print("按 Ctrl+C 停止服务")
    print("-" * 50)
    
    asyncio.run(main())