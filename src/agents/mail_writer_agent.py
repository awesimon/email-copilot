from typing import Literal

from autogen_agentchat.agents import AssistantAgent
from pydantic import BaseModel

from autogen_agentchat.ui import Console

from llm.model_client import model_client
from prompt import email_prompt
import asyncio

def get_mail_writer_agent():
    planning_agent = AssistantAgent(
        "MailWriterAgent",
        description="An agent for write emails based on user's instructions.",
        model_client=model_client,
        system_message="""
        You are a mail writer agent responsible for writing emails based on user instructions. Then ask user for confirmation.
        
        To: [recipient]
        Subject: [subject]
        Content: [content]
        
        Would you like me to send this email? Please confirm or provide modifications."
        
        """, )
    return planning_agent
