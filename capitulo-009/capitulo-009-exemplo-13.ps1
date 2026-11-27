# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-13.ps1
Add-Content test_calc.py "# tampered"
New-Item notes.txt -ItemType File | Out-Null
Add-Content calc.py 'api_key = "abcdef1234567890xyz"'
python check_diff.py --allow calc.py
$LASTEXITCODE