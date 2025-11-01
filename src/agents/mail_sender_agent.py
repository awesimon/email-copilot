from typing import Literal

from autogen_agentchat.agents import AssistantAgent
from pydantic import BaseModel

from autogen_agentchat.ui import Console
from tools.mail_tool import send_email
from llm.model_client import model_client
from prompt import email_prompt
import asyncio

def get_mail_sender_agent():
    mail_agent = AssistantAgent(
        "MailSenderAgent",
        description="An agent for generating and sending email replies",
        model_client=model_client,
        tools=[send_email],
        system_message=f"""
        You are an intelligent Email Sender Agent responsible for sending email replies.
        Before calling the tool [send_email], you must confirm with the user if the email is correct.
        IMPORTANT:
        - Include proper email formatting and etiquette
        - If the original email had a subject, you can use "Re: [original subject]" format
        
        """, )
    return mail_agent
