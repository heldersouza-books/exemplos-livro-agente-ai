$env:LLM_BASE_URL = "[URL_BASE_DO_PROVEDOR]"
$env:LLM_MODEL = "<nome-do-modelo-que-voce-escolheu>"
$secure = Read-Host "Chave de API" -AsSecureString
$env:LLM_API_KEY = [System.Net.NetworkCredential]::new("", $secure).Password