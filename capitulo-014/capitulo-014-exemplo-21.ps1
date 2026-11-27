# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-014/capitulo-014-exemplo-21.ps1
$env:AGENT_DRY_RUN = "1"
python agent.py "Resuma o about.txt e salve como nota chamada teste-simulado."
Remove-Item Env:AGENT_DRY_RUN