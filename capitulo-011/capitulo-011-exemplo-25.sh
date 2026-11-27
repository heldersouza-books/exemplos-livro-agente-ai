cfg="$HOME/Library/Application Support/Claude/claude_desktop_config.json"   # exemplo: ajuste ao seu host
cp "$cfg" "$cfg.bak"
python -m json.tool "$cfg"
