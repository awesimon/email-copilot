from autogen_core.models import ModelInfo, ModelFamily
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv
import os
load_dotenv()

base_url = os.environ.get("OPENAI_BASE_URL")
model_name = os.environ.get("OPENAI_MODEL")
api_key = os.environ.get("OPENAI_API_KEY")

model_client = OpenAIChatCompletionClient(
    model=model_name,
    api_key=api_key,
    base_url=base_url,
    model_info=ModelInfo(vision=False, function_calling=True,
                         json_output=True,
                         structured_output=True, family=ModelFamily.ANY),
    parallel_tool_calls=False,
)
