# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-005/capitulo-005-exemplo-15.sh
sudo apt update && sudo apt install -y python3 python3-venv git
mkdir -p ~/projetos/cap01_toy_agent && cd ~/projetos/cap01_toy_agent
# copie o arquivo do Windows (troque SEU_USUARIO pelo seu nome de usuário do Windows)
cp /mnt/c/Users/SEU_USUARIO/cap01_toy_agent/toy_agent.py .
python3 -m venv .venv
source .venv/bin/activate
python3 toy_agent.py