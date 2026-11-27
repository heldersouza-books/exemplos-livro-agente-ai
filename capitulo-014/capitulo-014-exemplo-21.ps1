# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-014/capitulo-014-exemplo-21.ps1
$env:AGENT_DRY_RUN = "1"
python agent.py "Resuma o about.txt e salve como nota chamada teste-simulado."
Remove-Item Env:AGENT_DRY_RUN