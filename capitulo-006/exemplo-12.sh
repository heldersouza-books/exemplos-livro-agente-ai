echo 'FAKE_KEY=not-a-real-secret' > .env
ls -l .env
chmod 600 .env
ls -l .env
stat -c '%a %n' .env