# yha pr model rhega

from config import GOOGLE_API_KEY, GEMINI_MODEL
from langchain_google_genai import ChatGoogleGenerativeAI


def get_llm():
    return ChatGoogleGenerativeAI(
        google_api_key=GOOGLE_API_KEY, model=GEMINI_MODEL, temperature=0.7
    )
