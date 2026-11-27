echo 'FAKE_KEY=not-a-real-secret' > .env
ls -l .env
chmod 600 .env
ls -l .env
stat -f '%Lp %N' .env

printf '.env\n.venv/\n.DS_Store\n' > .gitignore
git init -q
git check-ignore -v .env .venv .DS_Store