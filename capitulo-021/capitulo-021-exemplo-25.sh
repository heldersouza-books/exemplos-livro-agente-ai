# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-25.sh
mkdir -p workspace/docs
cat > workspace/docs/about.md <<'EOF'

Este é um projeto fictício de exemplo para o Capítulo 20.
Ele descreve um pipeline de ingestão e busca sobre documentos locais.
EOF
cat > workspace/docs/notas.md <<'EOF'
- Reuniões: terça às 10h.
- Prazos: 15 de cada mês.
EOF

python ingest.py workspace/docs

export AGENT_WORKSPACE=workspace
python fw_agent.py "Sobre o que fala o about.md?"