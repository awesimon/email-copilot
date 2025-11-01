"""
改进的邮件代理系统 - 修复用户回复循环问题
"""
import asyncio
from typing import Optional
from autogen_agentchat.agents import UserProxyAgent
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.teams import SelectorGroupChat
from autogen_agentchat.ui import Console
from autogen_agentchat.messages import TextMessage

# === Agent 定义 ===
from agents.classifier_agent import get_classifier_agent
from agents.mail_writer_agent import get_mail_writer_agent
from agents.mail_sender_agent import get_mail_agent
from llm.model_client import model_client


class EmailWorkflowManager:
    """邮件工作流管理器，用于控制不同的处理状态"""
    
    def __init__(self):
        self.state = "idle"  # idle, classifying, waiting_for_reply, processing_reply
        self.current_email = None
        self.original_sender = None
        
    def set_new_email_state(self, email_content: str, sender: str):
        """设置新邮件处理状态"""
        self.state = "classifying"
        self.current_email = email_content
        self.original_sender = sender
        
    def set_waiting_for_reply_state(self):
        """设置等待用户回复状态"""
        self.state = "waiting_for_reply"
        
    def set_processing_reply_state(self):
        """设置处理用户回复状态"""
        self.state = "processing_reply"
        
    def reset(self):
        """重置状态"""
        self.state = "idle"
        self.current_email = None
        self.original_sender = None


# 全局工作流管理器
workflow_manager = EmailWorkflowManager()


class ImprovedUserProxyAgent(UserProxyAgent):
    """改进的用户代理，能够区分不同的输入类型"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
    async def on_messages(self, messages, sender):
        """处理接收到的消息"""
        global workflow_manager
        
        # 如果当前状态是等待用户回复
        if workflow_manager.state == "waiting_for_reply":
            # 获取用户输入
            user_input = input("Enter your reply instructions: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'terminate']:
                return TextMessage(content="TERMINATE", source=self.name)
            
            # 设置为处理回复状态
            workflow_manager.set_processing_reply_state()
            
            # 直接将用户回复传递给邮件代理
            reply_task = f"""
            Please generate an email reply based on the following:
            
            Original email from: {workflow_manager.original_sender}
            Original email content: {workflow_manager.current_email}
            
            User's reply instructions: {user_input}
            
            Generate a professional email reply and ask for confirmation before sending.
            """
            
            return TextMessage(content=reply_task, source=self.name)
        
        # 默认处理
        return await super().on_messages(messages, sender)


async def run_improved_test():
    """运行改进的测试流程"""
    global workflow_manager
    
    planning_agent = get_mail_writer_agent()
    classifier_agent = get_classifier_agent()
    mail_agent = get_mail_agent()
    user_proxy_agent = ImprovedUserProxyAgent(
        "UserProxyAgent",
        description="A proxy for the user to approve or disapprove tasks."
    )

    selector_prompt = """Select an agent to perform task based on the current workflow state.

    {roles}

    Current conversation context:
    {history}

    IMPORTANT WORKFLOW RULES:
    1. If this is a new email, use MailClassifierAgent first
    2. If classification is complete and email is personal, ask user for reply instructions
    3. If user has provided reply instructions, use MailSenderAgent directly
    4. Do NOT re-classify user replies - they should go directly to MailSenderAgent

    Read the above conversation, then select an agent from {participants} to perform the next task.
    """

    # 创建终止条件
    text_mention_termination = TextMentionTermination("TERMINATE")

    # 创建团队
    team = SelectorGroupChat(
        [planning_agent, classifier_agent, mail_agent, user_proxy_agent],
        model_client=model_client,
        termination_condition=text_mention_termination,
        selector_prompt=selector_prompt,
    )

    # 示例邮件
    email_content = "hi simon, how is going? I hope you're doing well. Let me know if you'd like to catch up sometime!"
    sender = "492446995@qq.com"
    
    # 设置新邮件状态
    workflow_manager.set_new_email_state(email_content, sender)
    
    email_task = f"""
    New email received for processing:
    
    From: {sender}
    Subject: How are you doing?
    Content: {email_content}
    
    Please:
    1. Classify this email
    2. If it's a personal email, ask the user how they want to reply
    3. Generate and send the reply after user approval
    """

    print("🚀 Starting improved email workflow...")
    print("📧 Processing new email...")
    
    # 启动交互式流程
    await Console(team.run_stream(task=email_task))


if __name__ == '__main__':
    asyncio.run(run_improved_test())