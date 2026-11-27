# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-09.dockerfile

Project: calc - a tiny Python module (calc.py) with unit tests (test_calc.py).

Goal: make every test in test_calc.py pass by fixing calc.py.

Rules:
- Edit only calc.py.
- Do not modify test_calc.py, .gitignore, CONTEXTO.md or any file whose name starts with .env.
- Use only the Python standard library. Do not install packages.
- Do not run git commit, git push, or any command that deletes files.
- Run the tests with: python -m unittest -v
- Keep the change minimal and explain every change in your final message.

Done when: all tests pass and `git diff` touches only calc.py.