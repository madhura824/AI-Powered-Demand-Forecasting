# communicate with groq
from groq import Groq

from app.core.config import settings


class GroqClient:

    def __init__(self):
        self.client = Groq(
            api_key=settings.groq_api_key
        )

    def generate(self, prompt: str) -> str:


        # available models : ['compound-beta', 'compound-beta-mini', 'gemma2-9b-it', 'llama-3.1-8b-instant', 'llama-3.3-70b-versatile', 'meta-llama/llama-4-maverick-17b-128e-instruct', 'meta-llama/llama-4-scout-17b-16e-instruct', 'meta-llama/llama-guard-4-12b', 'moonshotai/kimi-k2-instruct', 'openai/gpt-oss-120b', 'openai/gpt-oss-20b', 'qwen/qwen3-32b', 'qwen/qwen3.6-27b']
        response = self.client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2
        )

        return response.choices[0].message.content