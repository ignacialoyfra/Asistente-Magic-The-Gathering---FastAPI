import os
import boto3
from deepagents import create_deep_agent
from pydantic import BaseModel, Field
from langchain_aws import ChatBedrockConverse
import traceback


os.environ["AWS_BEARER_TOKEN_BEDROCK"] = ""

client = boto3.client(
    service_name = "bedrock-runtime",
    region_name = "us-east-1"
)

class QuestionReport(BaseModel):
    analysis: str = Field(description="analysis of agent")
    score: float = Field(description="analysis score")
    response_final: bool = Field(description="response classification")

SYSTEM_PROMPT =  """
Your task is to analyze the assistant's question and determine if it's related to Magic: The Gathering cards.
You must submit the analysis, a (floating) score that simulates a semantic search, and finally, a true/false result indicating whether the user's question is related to the card; true means it is, and false means it isn't.
Please respond in Spanish.
"""

REGION = "us-east-1"
MODEL_HAIKU = "us.anthropic.claude-3-5-haiku-20241022-v1:0"


agent = create_deep_agent(
    response_format=QuestionReport,
    system_prompt=SYSTEM_PROMPT,
    model=ChatBedrockConverse(
        model=MODEL_HAIKU,
        region_name=REGION,
        temperature=0.3,
        max_tokens=2048,
        client=client
    )

)

def get_classifier_question_user(question:str) -> bool:
    try:
        result = agent.invoke({
        "messages": [{
            "role": "user",
            "content": question
            }]
        })
        sr = result["structured_response"]
        print("====================================== RESPONSE AGENT ======================================")
        print(sr.response_final)
        print(sr.score)
        print(sr.analysis)
        print("=============================================================================================")
        return sr.response_final
    except Exception as e:
        print(f"Ha ocurrido un error inesperado: {e}")
        traceback.print_exc()
        return False
