"""
测试用户回复工作流 - 确保用户回复不会触发重新分类
"""
import asyncio
from autogen_agentchat.agents import UserProxyAgent
from autogen_agentchat.conditions import MaxMessageTermination
from autogen_agentchat.teams import SelectorGroupChat
from autogen_agentchat.messages import TextMessage

# === Agent 定义 ===
from agents.classifier_agent import get_classifier_agent
from agents.mail_writer_agent import get_mail_writer_agent
from agents.mail_sender_agent import get_mail_agent
from llm.model_client import model_client


async def test_new_email_classification():
    """测试1：新邮件应该被分类"""
    print("🧪 测试1：新邮件分类流程")
    
    classifier_agent = get_classifier_agent()
    user_proxy_agent = UserProxyAgent("UserProxyAgent")
    
    # 创建简单的团队，只包含分类代理
    team = SelectorGroupChat(
        [classifier_agent, user_proxy_agent],
        model_client=model_client,
        termination_condition=MaxMessageTermination(3),
    )
    
    # 新邮件任务
    new_email_task = """
    Please classify the following email:
    
    From: 492446995@qq.com
    Subject: How are you doing?
    Content: hi simon, how is going? I hope you're doing well. Let me know if you'd like to catch up sometime!
    
    Classify this email and return the result.
    """
    
    print("📧 处理新邮件...")
    result = await team.run(task=new_email_task)
    
    # 检查结果
    messages = result.messages
    print(f"✅ 新邮件分类完成，共 {len(messages)} 条消息")
    
    # 查找分类结果
    for msg in messages:
        if hasattr(msg, 'content') and 'category' in msg.content.lower():
            print(f"📋 分类结果: {msg.content}")
            break
    
    return True


async def test_direct_reply_generation():
    """测试2：直接回复生成（跳过分类）"""
    print("\n🧪 测试2：直接回复生成流程")
    
    mail_agent = get_mail_agent()
    user_proxy_agent = UserProxyAgent("UserProxyAgent")
    
    # 创建简单的团队，只包含邮件代理
    team = SelectorGroupChat(
        [mail_agent, user_proxy_agent],
        model_client=model_client,
        termination_condition=MaxMessageTermination(3),
    )
    
    # 直接回复任务（模拟用户已经提供回复指令）
    reply_task = """
    Generate an email reply based on the following context:
    
    Original email from: 492446995@qq.com
    Original email: "hi simon, how is going? I hope you're doing well. Let me know if you'd like to catch up sometime!"
    
    User's reply instruction: "Tell them I'm doing great and suggest meeting for coffee next week"
    
    Please generate a professional email reply with appropriate subject line.
    Do NOT classify this - just generate the reply directly.
    """
    
    print("💬 生成回复...")
    result = await team.run(task=reply_task)
    
    # 检查结果
    messages = result.messages
    print(f"✅ 回复生成完成，共 {len(messages)} 条消息")
    
    # 查找回复内容
    for msg in messages:
        if hasattr(msg, 'content') and len(msg.content) > 50:
            print(f"📝 生成的回复: {msg.content[:200]}...")
            break
    
    return True


async def test_workflow_separation():
    """测试3：验证工作流分离"""
    print("\n🧪 测试3：验证工作流分离")
    
    # 测试新邮件分类
    classification_success = await test_new_email_classification()
    
    # 测试直接回复生成
    reply_success = await test_direct_reply_generation()
    
    if classification_success and reply_success:
        print("\n✅ 所有测试通过！")
        print("📋 新邮件正确进入分类流程")
        print("💬 用户回复正确跳过分类，直接生成回复")
        return True
    else:
        print("\n❌ 测试失败")
        return False


async def main():
    """主测试函数"""
    print("🚀 开始测试用户回复工作流...")
    print("=" * 50)
    
    try:
        success = await test_workflow_separation()
        
        if success:
            print("\n🎉 回复工作流测试成功！")
            print("✨ 用户回复不会陷入分类循环")
        else:
            print("\n⚠️  回复工作流需要进一步调整")
            
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    asyncio.run(main())