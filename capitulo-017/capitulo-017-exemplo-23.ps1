# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-017/capitulo-017-exemplo-23.ps1
$env:AGENT_MAX_STEPS = "1"
python fw_agent.py "Leia o about.txt e resuma em uma frase."
$LASTEXITCODE
Remove-Item Env:AGENT_MAX_STEPS