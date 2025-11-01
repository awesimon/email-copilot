from typing import Literal

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import StructuredMessage
from pydantic import BaseModel

from autogen_agentchat.ui import Console

from llm.model_client import model_client
from prompt import email_prompt
import asyncio



class AgentResponse(BaseModel):
    # email: str
    category: Literal["Inquiry", "Notification", "Complaint", "Meeting Invitation", "Advertisement", "News", "Others"]
# register_message(StructuredMessage[AgentResponse])

# Define a tool that searches the web for information.
# For simplicity, we will use a mock function here that returns a static string.
async def web_search(query: str) -> str:
    """Find information on the web"""
    return "AutoGen is a programming framework for building multi-agent applications."


email = """
Trump’s Washington
How President Trump is changing government, the country and its politics.
Good evening. President Trump said he’d “love” to run for a third term. We’re looking at how his dalliance with the concept is already shaping politics — and we’ll map out his National Guard deployments. We’ll start with the headlines.
"""
email2 = """
hi simon, how is going?
"""

def get_classifier_agent():
    agent = AssistantAgent(
        name="MailClassifierAgent",
        model_client=model_client,
        system_message=email_prompt,
    )
    return agent

#
# async def main() -> None:
#     agent = get_classifier_agent()
#     await Console(agent.run_stream(task=email))
#     await agent.close()
#
#
# asyncio.run(main())
