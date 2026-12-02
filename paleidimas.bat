@echo off
set "IP_CONFIG_SCRIPT=%~dp0ip-config.py"
start "" powershell.exe -NoExit -Command "python $env:IP_CONFIG_SCRIPT"
exit