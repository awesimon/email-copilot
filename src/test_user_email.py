"""
测试用户提供的邮件内容
From: "492446995@qq.com" 
Subject: "How are you doing?" 
Content: hi simon, how is going?
"""
import asyncio
import sys
import os

# 添加src目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from graph_email_workflow import EmailGraphWorkflow


async def test_user_email():
    """测试用户提供的邮件内容"""
    print("🚀 开始测试用户邮件...")
    print("=" * 50)
    
    # 创建图工作流
    workflow = EmailGraphWorkflow()
    
    # 用户提供的邮件内容
    test_email = {
        "sender": "492446995@qq.com",
        "subject": "How are you doing?", 
        "content": "hi simon, how is going?"
    }
    
    print(f"📧 测试邮件:")
    print(f"   发件人: {test_email['sender']}")
    print(f"   主题: {test_email['subject']}")
    print(f"   内容: {test_email['content']}")
    print("-" * 50)
    
    try:
        # 处理邮件
        result = await workflow.process_email(
            sender=test_email["sender"],
            subject=test_email["subject"], 
            content=test_email["content"]
        )
        
        print("✅ 邮件处理完成!")
        print(f"📊 处理结果:")
        print(f"   分类: {result.get('classification', 'Unknown')}")
        print(f"   置信度: {result.get('confidence', 'N/A')}")
        print(f"   需要回复: {result.get('needs_reply', 'N/A')}")
        print(f"   状态: {result.get('status', 'Unknown')}")
        
        if result.get('reply_content'):
            print(f"📝 生成的回复:")
            print(f"   {result['reply_content']}")
            
        if result.get('action_taken'):
            print(f"🎯 执行的操作: {result['action_taken']}")
            
    except Exception as e:
        print(f"❌ 处理邮件时出错: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_user_email())