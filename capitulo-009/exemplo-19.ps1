Invoke-WebRequest -Uri "URL_OFICIAL_DO_INSTALADOR" -OutFile instalador.ps1
Get-Content instalador.ps1 | more