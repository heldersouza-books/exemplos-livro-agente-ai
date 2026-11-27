# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-30.ps1
python -m agentlab.config
$env:LLM_MODEL = 'modelo-da-sessao'
python -m agentlab.config
Remove-Item Env:LLM_MODEL