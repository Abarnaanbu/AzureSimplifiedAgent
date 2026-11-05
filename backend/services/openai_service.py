from openai import AzureOpenAI
from config import settings

client = AzureOpenAI(
    api_key=settings.OPENAI_API_KEY,
    azure_endpoint=settings.OPENAI_ENDPOINT,
    api_version="2024-02-15-preview"
)

def ask_gpt(
    prompt: str,
    deployment: str | None = None,
    json_mode: bool = False
):
    request_options = {}
    if json_mode:
        request_options["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(
        model=deployment or settings.OPENAI_DEPLOYMENT,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        **request_options
    )

    return response.choices[0].message.content
