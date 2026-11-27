# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-12.ps1
mkdir workspace\inbox
echo "pdf falso"  | Out-File -Encoding UTF8 workspace\inbox\boleto.pdf
echo "imagem"     | Out-File -Encoding UTF8 workspace\inbox\foto.jpg
echo "desconhece" | Out-File -Encoding UTF8 workspace\inbox\coisa.xyz
Copy-Item plan.json workspace\
$env:AGENT_WORKSPACE = "workspace"
python fw_agent.py "Organize a inbox e me mostre o resultado."