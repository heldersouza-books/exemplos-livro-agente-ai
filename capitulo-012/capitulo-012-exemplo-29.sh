# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-012/capitulo-012-exemplo-29.sh
cd ../cap09_agent_local
source .venv/bin/activate
python local_agent.py "Liste cada linha de app.log que contém ERROR. Cite cada evidência no formato arquivo:linha seguido do trecho exato entre aspas." > resposta.txt
cat resposta.txt
python ../cap11_contexto/check_citations.py resposta.txt --workspace workspace
python ../cap11_contexto/analyze_log.py