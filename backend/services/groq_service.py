import os
from groq import Groq
from dotenv import load_dotenv
import asyncio
from functools import partial

load_dotenv()

# ============================================================
# ⚠️  GROQ_API_KEY is loaded from .env — make sure it's set
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"
# ============================================================

async def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0.3, max_tokens: int = 2048) -> str:
    loop = asyncio.get_event_loop()
    func = partial(
        client.chat.completions.create,
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    response = await loop.run_in_executor(None, func)
    return response.choices[0].message.content

async def call_llm_stream(system_prompt: str, user_prompt: str):
    loop = asyncio.get_event_loop()
    func = partial(
        client.chat.completions.create,
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.4,
        max_tokens=1024,
        stream=True
    )
    stream = await loop.run_in_executor(None, func)
    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
