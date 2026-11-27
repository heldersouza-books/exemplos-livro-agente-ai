# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-27.ps1
$task = "AgentDaily"
$script = "$PWD\run_daily.bat"
schtasks /Create /SC DAILY /ST 08:00 /TN $task /TR "`"$script`"" /RL HIGHEST /F
schtasks /Query /TN $task /V /FO LIST
schtasks /Run /TN $task
schtasks /Query /TN $task /V /FO LIST | Select-String "Last Result"
schtasks /Delete /TN $task /F