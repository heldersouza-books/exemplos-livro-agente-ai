# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-019/capitulo-019-exemplo-35.ps1
python make_attack_docs.py
$env:RUN_REGRESSION = "1"
python -m unittest -v test_regression