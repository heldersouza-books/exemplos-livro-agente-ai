from openai import OpenAI
import os

client = OpenAI(api_key=os.environ["LLM_API_KEY"])

response = client.chat.completions.create(
    model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "system", "content": "Você é um classificador de texto."},
        {"role": "user", "content": "Classifique o seguinte texto como técnico ou não-técnico: 'O agente chamou a ferramenta list_files para ler o diretório.'"}
    ],
    max_tokens=200,
    temperature=0.0
)

print(response.choices[0].message.content)