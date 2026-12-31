from functools import lru_cache # lru_cache is used to cache the chat model instance for performance optimization
from langchain_aws import ChatBedrock
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from app.config import settings
from app.services.aws_client import bedrock_runtime_client


@lru_cache(maxsize=1)
def chat_model():
    return ChatBedrock(
        model_id=settings.bedrock_chat_model,client=bedrock_runtime_client(),
        region_name=settings.aws_region,model_kwargs={"temperature":0,"max_tokens":1024}
    )

def respond(system,question):
    output=chat_model().invoke([SystemMessage(content=system),HumanMessage(content=question)])
    if isinstance(output,str):
        return output
    if isinstance(output,list):
        return "\n".join(x.get("text","") for x in output if isinstance(x,dict)).strip()
    return str(output)