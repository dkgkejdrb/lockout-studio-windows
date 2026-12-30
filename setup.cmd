@echo off
rem Checks what is installed. Installs nothing. Add --test to run the self-test too.
setlocal
set "PYTHONUTF8=1"
pushd "%~dp0"
if not exist server\app.py exit /b 1
call windows\find-python.cmd
if not defined STUDIO_PY goto nopython
%STUDIO_PY% -m server.windows check %*
exit /b %errorlevel%
:nopython
chcp 65001 >nul
type windows\no-python.txt 1>&2
exit /b 1
