# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-004/capitulo-004-exemplo-01.sh
ollama serve                      # outro terminal, se o servidor não estiver ativo
ollama pull llama3.1
python3 codigo/cap03/model_probe.py
python3 codigo/cap03/model_probe.py llama3.1