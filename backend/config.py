from dotenv import load_dotenv
import os

load_dotenv()

class Settings:

    APP_NAME = os.getenv("APP_NAME")

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
    OPENAI_FAST_DEPLOYMENT = os.getenv(
        "AZURE_OPENAI_FAST_DEPLOYMENT", OPENAI_DEPLOYMENT
    )
    OPENAI_REASONING_DEPLOYMENT = os.getenv(
        "AZURE_OPENAI_REASONING_DEPLOYMENT", OPENAI_DEPLOYMENT
    )

    POSTGRES_HOST = os.getenv("POSTGRES_HOST")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT")
    POSTGRES_DB = os.getenv("POSTGRES_DB")
    POSTGRES_USER = os.getenv("POSTGRES_USER")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")

    SECRET_KEY = os.getenv("SECRET_KEY")
    AZURE_SUBSCRIPTION_ID = os.getenv("AZURE_SUBSCRIPTION_ID")
    AZURE_AGENT_EXECUTION_ENABLED = os.getenv(
        "AZURE_AGENT_EXECUTION_ENABLED", "false"
    ).lower() == "true"
    AZURE_AGENT_EXECUTION_APPROVAL_TOKEN = os.getenv(
        "AZURE_AGENT_EXECUTION_APPROVAL_TOKEN"
    )
    AZURE_AGENT_APPROVER_NAME = os.getenv(
        "AZURE_AGENT_APPROVER_NAME", "configured-approver"
    )
    AZURE_AGENT_APPROVAL_TTL_SECONDS = int(
        os.getenv("AZURE_AGENT_APPROVAL_TTL_SECONDS", "600")
    )

settings = Settings()