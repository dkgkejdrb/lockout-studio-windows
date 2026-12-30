@echo off
rem Blockout Studio on Windows. Usage: studio [--port 8771] [--no-open]
rem "studio mcp" is the bridge that Claude Code and Codex start by themselves.
setlocal
set "PYTHONUTF8=1"
set "PYTHONUNBUFFERED=1"
pushd "%~dp0"
if not exist server\app.py exit /b 1
call windows\find-python.cmd
if not defined STUDIO_PY goto nopython
if /i "%~1"=="mcp" goto mcp
set "STUDIO_LOOP=1"
%STUDIO_PY% -m server.app %*
:again
if not "%errorlevel%"=="75" exit /b %errorlevel%
%STUDIO_PY% -m server.app %* --no-open
goto again
:mcp
%STUDIO_PY% -m server.mcp
exit /b %errorlevel%
:nopython
chcp 65001 >nul
type windows\no-python.txt 1>&2
exit /b 1
