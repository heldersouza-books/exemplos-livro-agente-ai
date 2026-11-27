# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-020/capitulo-020-exemplo-22.sh
mkdir -p ~/.config/systemd/user
cp agent-daily.service agent-daily.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now agent-daily.timer
systemctl --user list-timers | grep agent-daily
systemctl --user start agent-daily.service
journalctl --user -u agent-daily.service -n 100 --no-pager