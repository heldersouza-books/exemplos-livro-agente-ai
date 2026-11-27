$cfg = "$env:APPDATA\Claude\claude_desktop_config.json"   # exemplo: ajuste ao seu host
Copy-Item $cfg "$cfg.bak"
python -m json.tool $cfg
