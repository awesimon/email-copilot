import asyncio

from autogen_agentchat.agents import UserProxyAgent
from autogen_agentchat.conditions import TextMentionTermination, FunctionCallTermination, HandoffTermination
from autogen_agentchat.messages import HandoffMessage
from autogen_agentchat.teams import SelectorGroupChat, Swarm
from autogen_agentchat.ui import Console

# === 你的 Agent 定义 ===
from agents.classifier_agent import get_classifier_agent
from agents.mail_writer_agent import get_mail_writer_agent
from agents.mail_sender_agent import get_mail_sender_agent
from agents.user_reply_agent import get_user_reply_agent
from llm.model_client import model_client


# === 2️⃣ 启动主流程 ===
async def run_test():
    mail_writer_agent = get_mail_writer_agent()
    classifier_agent = get_classifier_agent()
    mail_sender_agent = get_mail_sender_agent()
    user_reply_agent = get_user_reply_agent()

    # 定义选择器提示，确保正确的工作流顺序
    selector_prompt = """Select an agent to perform task based on the workflow context.

    Agents: {roles}
    
    WORKFLOW RULES:
    1. For NEW EMAIL processing: Use MailClassifierAgent first to classify the email
    2. After classification, if email is personal: Use UserAgent to ask user for reply instructions  
    3. When user provides REPLY INSTRUCTIONS: Use MailWriterAgent to generate reply email
    4. For email sending confirmation: Use MailSenderAgent to send the email

    IMPORTANT: User responses that contain reply instructions should go to MailWriterAgent, 
    NOT back to MailClassifierAgent. Only classify NEW incoming emails.
    
    Current participants: {participants}
    History: {history}
    """

    task = """
    使用 MailClassifierAgent 对下面的邮件进行分类，如果需要回复则询问用户如何回复，然后生成回复邮件并确认发送：
    -------email income content start------
    From: "492446995@qq.com"
    Subject: "How are you doing?"
    Content: hi simon, how is going?
    -------email income content end------
    """

    termination = FunctionCallTermination("send_email")

    # 使用SelectorGroupChat来确保正确的agent选择
    team = SelectorGroupChat(
        [classifier_agent, mail_writer_agent, mail_sender_agent, user_reply_agent],
        model_client=model_client,
        selector_prompt=selector_prompt,
        termination_condition=termination
    )

    async def run_team_stream() -> None:
        task_result = await Console(team.run_stream(task=task))
        last_message = task_result.messages[-1]

        while isinstance(last_message, HandoffMessage) and last_message.target == "UserAgent":
            user_message = input("User Email instructions: ")
            
            # 处理Unicode编码问题，确保字符串正确编码
            try:
                # 清理可能的代理对字符
                user_message = user_message.encode('utf-8', errors='ignore').decode('utf-8')
            except UnicodeError:
                user_message = user_message.encode('ascii', errors='ignore').decode('ascii')

            task_result = await Console(
                team.run_stream(task=HandoffMessage(source="UserAgent", target=last_message.source, content=user_message))
            )
            last_message = task_result.messages[-1]

    # Use asyncio.run(...) if you are running this in a script.
    await run_team_stream()
    await model_client.close()


if __name__ == '__main__':
    asyncio.run(run_test())
