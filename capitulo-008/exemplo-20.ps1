$secure = Read-Host 'LLM_API_KEY' -AsSecureString
$env:LLM_API_KEY = [System.Net.NetworkCredential]::new('', $secure).Password