# app/services/llm_service.py
import os
from openai import AsyncOpenAI

_client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])

async def review_with_llm(prompt: str) -> str:
    resp = await _client.chat.completions.create(
        model="gpt-4o-mini",  # pick your model
        messages=[
            {"role": "system", "content": "You are a rigorous code reviewer."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=800,
    )
    content = resp.choices[0].message.content
    if content is None:
        raise ValueError("OpenAI API returned None content")
    return content
