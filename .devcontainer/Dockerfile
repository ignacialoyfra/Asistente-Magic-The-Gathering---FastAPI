FROM python:3.12-slim

LABEL maintainer="MTG Assistant"
LABEL description="Dev container - FastAPI, LangChain, LangGraph, Bedrock, HuggingFace, DeepAgents"

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/workspace

# AWS Bedrock
ENV AWS_DEFAULT_REGION=us-east-1

WORKDIR /workspace

# Dependencias del sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Dependencias Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir \
    "fastapi>=0.115.0" \
    "uvicorn>=0.30.0" \
    "httpx>=0.27.0" \
    "pydantic>=2.9.0" \
    "langchain>=0.3.0" \
    "langchain-core>=0.3.0" \
    "langchain-community>=0.3.0" \
    "langgraph>=0.4.0" \
    "langchain-aws>=1.3.0" \
    "boto3>=1.35.0" \
    "langchain-huggingface>=0.1.0" \
    "sentence-transformers>=3.0.0" \
    "deepagents>=0.4.0" \
    "scikit-learn>=1.5.0" \
    "numpy>=1.26.0" \
    "pytest>=8.0.0" \
    "pytest-asyncio>=0.24.0" \
    "ruff>=0.8.0" \
    "mypy>=1.11.0"

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]