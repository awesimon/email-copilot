"""
专门测试Simon的邮件内容，触发完整的回复生成流程
From: "492446995@qq.com" 
Subject: "How are you doing?" 
Content: hi simon, how is going?
"""
import asyncio
import sys
import os

# 添加src目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from advanced_graph_workflow import AdvancedEmailGraphWorkflow


async def test_simon_email_advanced():
    """使用高级图工作流测试Simon的邮件"""
    print("🚀 使用高级图工作流测试Simon的邮件...")
    print("=" * 60)
    
    # 创建高级图工作流
    workflow = AdvancedEmailGraphWorkflow()
    
    # Simon的邮件内容
    simon_email = {
        "sender": "492446995@qq.com",
        "subject": "How are you doing?", 
        "content": "hi simon, how is going?"
    }
    
    print(f"📧 Simon的邮件:")
    print(f"   发件人: {simon_email['sender']}")
    print(f"   主题: {simon_email['subject']}")
    print(f"   内容: {simon_email['content']}")
    print("-" * 60)
    
    try:
        # 处理邮件
        result = await workflow.process_email(
            sender=simon_email["sender"],
            subject=simon_email["subject"], 
            content=simon_email["content"]
        )
        
        print("✅ 邮件处理完成!")
        print(f"📊 详细处理结果:")
        for key, value in result.items():
            if key == 'messages' and isinstance(value, list):
                print(f"   {key}: {len(value)} 条消息")
                # 显示最后几条重要消息
                for i, msg in enumerate(value[-3:], 1):
                    if hasattr(msg, 'content'):
                        content = msg.content[:100] + "..." if len(msg.content) > 100 else msg.content
                        print(f"     消息{i}: {content}")
            else:
                print(f"   {key}: {value}")
                
    except Exception as e:
        print(f"❌ 处理邮件时出错: {str(e)}")
        import traceback
        traceback.print_exc()


async def test_simon_email_basic():
    """使用基础图工作流测试Simon的邮件"""
    print("\n" + "=" * 60)
    print("🚀 使用基础图工作流测试Simon的邮件...")
    print("=" * 60)
    
    from graph_email_workflow import EmailGraphWorkflow
    
    # 创建基础图工作流
    workflow = EmailGraphWorkflow()
    
    # Simon的邮件内容
    simon_email = {
        "sender": "492446995@qq.com",
        "subject": "How are you doing?", 
        "content": "hi simon, how is going?"
    }
    
    print(f"📧 Simon的邮件:")
    print(f"   发件人: {simon_email['sender']}")
    print(f"   主题: {simon_email['subject']}")
    print(f"   内容: {simon_email['content']}")
    print("-" * 60)
    
    try:
        # 处理邮件
        result = await workflow.process_email(
            sender=simon_email["sender"],
            subject=simon_email["subject"], 
            content=simon_email["content"]
        )
        
        print("✅ 邮件处理完成!")
        print(f"📊 详细处理结果:")
        for key, value in result.items():
            print(f"   {key}: {value}")
                
    except Exception as e:
        print(f"❌ 处理邮件时出错: {str(e)}")
        import traceback
        traceback.print_exc()


async def main():
    """运行所有测试"""
    await test_simon_email_advanced()
    await test_simon_email_basic()


if __name__ == "__main__":
    asyncio.run(main())