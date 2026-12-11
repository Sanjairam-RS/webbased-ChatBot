import os

from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

def get_llm(provider: str,model: str,) -> BaseChatModel:

    match provider:

        case "openai":
            return ChatOpenAI(
                model=model,
                api_key=os.environ["OPENAI_API_KEY"],
            )

        case "google":
            return ChatGoogleGenerativeAI(
                model=model,
                google_api_key=os.environ["GEMINI_API_KEY"],
            )

        case _:
            raise ValueError(
                f"Unsupported LLM provider: {provider}"
            )