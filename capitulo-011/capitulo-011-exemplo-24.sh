# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-011/capitulo-011-exemplo-24.sh
cfg="$HOME/.config/SEU_HOST/config.json"   # ajuste ao arquivo do seu host
cp "$cfg" "$cfg.bak"
python -m json.tool "$cfg"
