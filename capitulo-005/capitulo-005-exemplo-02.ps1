# Vale apenas para esta janela
$env:MINHA_VARIAVEL = 'valor'

# Persistente para o seu usuário (vale em novas janelas)
[Environment]::SetEnvironmentVariable('MINHA_VARIAVEL', 'valor', 'User')