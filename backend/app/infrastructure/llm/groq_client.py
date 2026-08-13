# communicate with groq
from groq import Groq

from app.core.config import settings


class GroqClient:

    def __init__(self):
        self.client = Groq(
            api_key=settings.groq_api_key
        )

    def generate(self, prompt: str) -> str:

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