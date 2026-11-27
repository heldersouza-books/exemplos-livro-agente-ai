# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-036/capitulo-036-exemplo-04.ps1
$body = @{
    contents = @(
        @{"role" = "user"; "parts" = @(@{"text" = "Explique em uma frase o que é um agent de IA."})}
    )
} | ConvertTo-Json

Invoke-RestMethod -Uri "https://generativelanguage.googleapis.com/v1beta/models/${env:GEMINI_MODEL}:generateContent" `
  -Method Post `
  -Headers @{"Content-Type" = "application/json"; "x-goog-api-key" = "$env:GEMINI_API_KEY"} `
  -Body $body