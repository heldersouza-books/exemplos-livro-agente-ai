cfg="$HOME/.config/SEU_HOST/config.json"   # ajuste ao arquivo do seu host
cp "$cfg" "$cfg.bak"
python -m json.tool "$cfg"
