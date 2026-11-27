# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-011/capitulo-011-exemplo-25.sh
cfg="$HOME/Library/Application Support/Claude/claude_desktop_config.json"   # exemplo: ajuste ao seu host
cp "$cfg" "$cfg.bak"
python -m json.tool "$cfg"
