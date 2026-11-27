# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-036/capitulo-036-exemplo-11.py
from google import genai
from google.genai import types
import os

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

response = client.models.generate_content(
    model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
    contents="Resuma os erros mais frequentes deste log: [inserir log aqui]",
    config=types.GenerateContentConfig(temperature=0.3, max_output_tokens=300)
)

print(response.text)