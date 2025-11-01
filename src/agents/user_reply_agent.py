from autogen_agentchat.agents import UserProxyAgent


def get_user_reply_agent():
    user_proxy_agent = UserProxyAgent("UserAgent",
                                      description="An agent for the user to input reply instructions and approve or disapprove sending or aborting the email.",
                                      )
    return user_proxy_agent
