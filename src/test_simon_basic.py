"""
测试Simon的邮件内容 - 使用基础图工作流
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


async def test_simon_email():
    """测试Simon的邮件内容"""
    print("🚀 测试Simon的邮件内容...")
    print("=" * 60)
    
    # 创建图工作流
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
        print("🔄 开始处理邮件...")
        result = await workflow.process_email(
            sender=simon_email["sender"],
            subject=simon_email["subject"], 
            content=simon_email["content"]
        )
        
        print("\n✅ 邮件处理完成!")
        print("📊 详细处理结果:")
        print("-" * 40)
        
        for key, value in result.items():
            if key == 'messages' and isinstance(value, list):
                print(f"📝 {key}: 共 {len(value)} 条消息")
                # 显示所有消息的内容
                for i, msg in enumerate(value, 1):
                    if hasattr(msg, 'content') and hasattr(msg, 'source'):
                        print(f"   消息 {i} ({msg.source}):")
                        # 格式化显示消息内容
                        content_lines = msg.content.split('\n')
                        for line in content_lines[:5]:  # 只显示前5行
                            if line.strip():
                                print(f"     {line}")
                        if len(content_lines) > 5:
                            print(f"     ... (还有 {len(content_lines) - 5} 行)")
                        print()
            else:
                print(f"🔍 {key}: {value}")
        
        # 特别检查是否有回复内容
        if 'reply_content' in result and result['reply_content']:
            print("💌 生成的回复内容:")
            print("-" * 40)
            print(result['reply_content'])
        elif 'messages' in result:
            # 从消息中查找回复内容
            for msg in result['messages']:
                if hasattr(msg, 'content') and ('回复' in msg.content or 'reply' in msg.content.lower()):
                    print("💌 找到回复相关内容:")
                    print("-" * 40)
                    print(msg.content)
                    break
                
    except Exception as e:
        print(f"❌ 处理邮件时出错: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_simon_email())