# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-017/capitulo-017-exemplo-23.ps1
$env:AGENT_MAX_STEPS = "1"
python fw_agent.py "Leia o about.txt e resuma em uma frase."
$LASTEXITCODE
Remove-Item Env:AGENT_MAX_STEPS