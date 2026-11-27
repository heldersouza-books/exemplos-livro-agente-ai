# RAM total em bytes (divida por 1073741824 para obter GB)
Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory
# Placa de vídeo NVIDIA, se existir
nvidia-smi