# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-25.sh
cp com.exemplo.agent.daily.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.exemplo.agent.daily.plist
launchctl print gui/$(id -u)/com.exemplo.agent.daily | head -n 30
launchctl kickstart -k gui/$(id -u)/com.exemplo.agent.daily
tail -n 50 logs/launchd.out.log logs/launchd.err.log
launchctl bootout gui/$(id -u)/com.exemplo.agent.daily