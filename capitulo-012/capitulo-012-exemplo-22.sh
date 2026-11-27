# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-012/capitulo-012-exemplo-22.sh
python lint_prompt.py tasks/bad_task.md
echo $?
python lint_prompt.py tasks/good_task.md
echo $?