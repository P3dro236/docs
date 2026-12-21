@echo off
setlocal
cd /d "%~dp0"
set "BASH_EXE=%ProgramFiles%\Git\bin\bash.exe"
if not exist "%BASH_EXE%" set "BASH_EXE=%LOCALAPPDATA%\Programs\Git\bin\bash.exe"
if not exist "%BASH_EXE%" (
echo Git for Windows ausente no caminho padrao. Consulte LEIA-ME.txt
pause
exit /b 1
)
for /f "delims=" %%i in ('powershell.exe -NoProfile -Command "[Environment]::GetFolderPath('DesktopDirectory')"') do set "DESK=%%i"
if not defined DESK exit /b 1
"%BASH_EXE%" ./instalar.sh "%DESK%"
if not errorlevel 1 start "" "%DESK%\docs\.agents\docs-20261221\index.html"
pause
