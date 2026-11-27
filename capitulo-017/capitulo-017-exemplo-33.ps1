# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-017/capitulo-017-exemplo-33.ps1
$env:LLM_BASE_URL = "[URL_BASE_DO_PROVEDOR]"
$env:LLM_API_KEY = "[SUA_CHAVE]"
$env:LLM_MODEL = "<nome-do-modelo-que-voce-escolheu>"
python fw_agent.py "Liste os arquivos do workspace."