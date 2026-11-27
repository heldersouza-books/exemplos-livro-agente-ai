# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-011/capitulo-011-exemplo-23.ps1
$cfg = "$env:APPDATA\Claude\claude_desktop_config.json"   # exemplo: ajuste ao seu host
Copy-Item $cfg "$cfg.bak"
python -m json.tool $cfg
