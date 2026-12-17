# Mantem a distro do WSL viva em segundo plano a partir do login no Windows. Nao reinicia o WSL nem mexe no .wslconfig.
# Uso (do WSL): powershell.exe -ExecutionPolicy Bypass -File "$(wslpath -w manter-wsl-ligado.ps1)" -Distro "$WSL_DISTRO_NAME"
param([Parameter(Mandatory)][string]$Distro)
$a = New-ScheduledTaskAction -Execute 'conhost.exe' -Argument "--headless wsl.exe -d $Distro --exec sleep infinity"
$g = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
Register-ScheduledTask -TaskName 'WSL ligado (Postiz)' -Action $a -Trigger $g -Settings $s -Force | Out-Null
Start-ScheduledTask -TaskName 'WSL ligado (Postiz)'
Write-Host 'Tarefa criada e iniciada: WSL ligado (Postiz)'
