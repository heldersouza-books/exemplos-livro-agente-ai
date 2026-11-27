# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-021/capitulo-021-exemplo-18.sh
mkdir -p workspace/logs_in
cat > workspace/logs_in/auth.log <<'EOF'
Jan 10 08:00:00 host sshd[1001]: Accepted password for alice from 10.0.0.1
Jan 10 08:00:12 host sshd[1002]: Failed password for root from 10.0.0.2
Jan 10 08:00:30 host sudo: alice : TTY=pts/0 ; PWD=/home/alice ; USER=root ; COMMAND=/bin/ls
Jan 10 08:01:00 host sshd[1005]: Invalid user admin from 10.0.0.3
EOF
export AGENT_WORKSPACE=workspace
python fw_agent.py "Faça a triagem dos logs e grave o resumo."