import os
from groq import Groq

client = Groq(
    api_key= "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"
)

models = client.models.list()

for model in models.data:
    print(model.id)