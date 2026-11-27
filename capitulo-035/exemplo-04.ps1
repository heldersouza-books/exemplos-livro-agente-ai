$body = @{
    model = "'$LLM_MODEL'"
    messages = @(
        @{"role" = "system"; "content" = "Você é um assistente técnico."},
        @{"role" = "user"; "content" = "Explique o que é um agent de IA em uma frase."}
    )
} | ConvertTo-Json

Invoke-RestMethod -Uri "https://api.openai.com/v1/chat/completions" `
  -Method Post `
  -Headers @{"Authorization" = "$env:LLM_API_KEY"} `
  -Body $body