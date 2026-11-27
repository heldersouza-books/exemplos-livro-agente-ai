mkdir workspace\inbox
echo "pdf falso"  | Out-File -Encoding UTF8 workspace\inbox\boleto.pdf
echo "imagem"     | Out-File -Encoding UTF8 workspace\inbox\foto.jpg
echo "desconhece" | Out-File -Encoding UTF8 workspace\inbox\coisa.xyz
Copy-Item plan.json workspace\
$env:AGENT_WORKSPACE = "workspace"
python fw_agent.py "Organize a inbox e me mostre o resultado."