import asyncio
from typing import TypedDict

from autogen_agentchat.agents import UserProxyAgent
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.teams import SelectorGroupChat
from autogen_agentchat.ui import Console

# === 你的 Agent 定义 ===
from agents.classifier_agent import get_classifier_agent
from agents.mail_writer_agent import get_mail_writer_agent
from agents.mail_sender_agent import get_mail_agent
from llm.model_client import model_client


# === 测试新邮件处理流程 ===
async def test_new_email_flow():
    print("=== 测试新邮件处理流程 ===")
    planning_agent = get_mail_writer_agent()
    classifier_agent = get_classifier_agent()
    mail_agent = get_mail_agent()
    user_proxy_agent = UserProxyAgent("UserProxyAgent",
                                      description="A proxy for the user to approve or disapprove tasks.")

    selector_prompt = """Select an agent to perform task.

    {roles}

    Current conversation context:
    {history}

    Read the above conversation, then select an agent
    from {participants} to perform the next task.
    When the task is complete, let the user approve or disapprove the task.
    """

    text_mention_termination = TextMentionTermination("TERMINATE")

    team = SelectorGroupChat(
        [planning_agent, classifier_agent, mail_agent, user_proxy_agent],
        model_client=model_client,
        termination_condition=text_mention_termination,
        selector_prompt=selector_prompt,
    )

    # 新邮件处理任务
    new_email_task = """
    following is the new email content, two steps: 1.classify the email; 2.if the email is from personal, ask the user how to reply, after approved by the user call MailSenderAgent to reply the email:
    --email_start--
    from: "492446995@qq.com"
    subject: "How are you doing?"
    hi simon, how is going? I hope you're doing well. Let me know if you'd like to catch up sometime!
    --email_end--
    """

    await Console(team.run_stream(task=new_email_task))


# === 测试用户回复流程 ===
async def test_user_reply_flow():
    print("\n=== 测试用户回复流程 ===")
    planning_agent = get_mail_writer_agent()
    classifier_agent = get_classifier_agent()
    mail_agent = get_mail_agent()
    user_proxy_agent = UserProxyAgent("UserProxyAgent",
                                      description="A proxy for the user to approve or disapprove tasks.")

    selector_prompt = """Select an agent to perform task.

    {roles}

    Current conversation context:
    {history}

    Read the above conversation, then select an agent
    from {participants} to perform the next task.
    When the task is complete, let the user approve or disapprove the task.
    """

    text_mention_termination = TextMentionTermination("TERMINATE")

    team = SelectorGroupChat(
        [planning_agent, classifier_agent, mail_agent, user_proxy_agent],
        model_client=model_client,
        termination_condition=text_mention_termination,
        selector_prompt=selector_prompt,
    )

    # 用户回复任务 - 这应该跳过分类直接生成回复
    user_reply_task = """
    User wants to reply to email from "492446995@qq.com" with subject "How are you doing?".
    
    User's reply instruction: "Tell them I'm doing great and ask if they want to meet for coffee next week."
    
    Please generate and send the reply email. Do not classify this user input.
    """

    await Console(team.run_stream(task=user_reply_task))


# === 主测试函数 ===
async def run_reply_tests():
    print("开始测试修改后的邮件回复流程...")
    
    # 测试1: 新邮件处理（应该包含分类）
    await test_new_email_flow()
    
    print("\n" + "="*50)
    
    # 测试2: 用户回复处理（应该跳过分类）
    await test_user_reply_flow()


if __name__ == '__main__':
    asyncio.run(run_reply_tests())