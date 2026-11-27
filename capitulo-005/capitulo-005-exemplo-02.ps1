# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-005/capitulo-005-exemplo-02.ps1
# Vale apenas para esta janela
$env:MINHA_VARIAVEL = 'valor'

# Persistente para o seu usuário (vale em novas janelas)
[Environment]::SetEnvironmentVariable('MINHA_VARIAVEL', 'valor', 'User')