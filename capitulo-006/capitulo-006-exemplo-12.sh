# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-006/capitulo-006-exemplo-12.sh
echo 'FAKE_KEY=not-a-real-secret' > .env
ls -l .env
chmod 600 .env
ls -l .env
stat -c '%a %n' .env