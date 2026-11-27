# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-007/capitulo-007-exemplo-17.sh
echo 'FAKE_KEY=not-a-real-secret' > .env
ls -l .env
chmod 600 .env
ls -l .env
stat -f '%Lp %N' .env

printf '.env\n.venv/\n.DS_Store\n' > .gitignore
git init -q
git check-ignore -v .env .venv .DS_Store