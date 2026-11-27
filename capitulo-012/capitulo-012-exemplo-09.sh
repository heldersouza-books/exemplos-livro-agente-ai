# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-012/capitulo-012-exemplo-09.sh

Project: prompt-tools - small command-line helpers that check prompts, context files, citations and agent logs.

Goal: keep the helpers correct, small and dependency-free.

Commands:
- Run all tests: `python -m unittest -v`
- Lint a task file: `python lint_prompt.py tasks/good_task.md`

Rules:
- Python 3.11+, standard library only. Do not install packages.
- Edit only the files named in the task. Never edit test_tools.py unless the task says so.
- Never read or write files named .env or .env.*.
- Do not run git commit, git push, or any command that deletes files.
- Keep every message to the user in Portuguese and every code comment in English.
- Explain every change in your final message and cite file and line.

Done when: `python -m unittest -v` ends with OK and `git diff` shows only the files named in the task.