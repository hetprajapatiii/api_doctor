import os
from dotenv import load_dotenv
from openai import OpenAI
from openai import OpenAIError
from urllib.parse import urlsplit
import logging

logger = logging.getLogger(__name__)

def clean_url(url:str)->str:
    parts = urlsplit(url)
    host = parts.netloc.split("@")[-1]
    clean = f"{parts.scheme}://{host}{parts.path}"
    return clean

def build_prompt(result:dict)->str:
    prompt = (
        "An API check failed. Explain the likely cause in simple words "
        "and suggest 2 things to try.\n"
        f"URL: {clean_url(result['url'])}\n"
        f"Status: {result['status']}\n"
        f"HTTP code: {result['status_code']}"
    )
    if result["error"]:
        prompt += f"\nError: {result['error']}"
    return prompt

def explain(result:dict)->str:
    # Read .env on every call, so edits apply without restarting Streamlit
    load_dotenv(override=True)
    try:
        client = OpenAI(api_key=os.getenv("LLM_API_KEY"),
                        base_url=os.getenv("LLM_BASE_URL"),timeout=30)
        response = client.chat.completions.create(
            model=os.getenv("LLM_MODEL"),
            messages=[{"role": "user", "content": build_prompt(result)}],
        )
        return response.choices[0].message.content
    except OpenAIError as e:
        logger.exception("LLM explanation failed")
        return f"Could not diagnose API."
if __name__=="__main__":
    result = {"url": "hello", "status": "http_error","status_code": 500, "error": True}

    print(explain(result))
    print(build_prompt(result))