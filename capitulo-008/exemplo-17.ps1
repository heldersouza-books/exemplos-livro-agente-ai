Copy-Item .env.example .env
icacls .env /inheritance:r /grant:r "${env:USERNAME}:(R,W)"
notepad .env