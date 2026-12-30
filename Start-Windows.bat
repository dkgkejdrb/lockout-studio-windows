@echo off
rem Double-click this file to start Blockout Studio on Windows.
title Blockout Studio
setlocal
chcp 65001 >nul
if not exist "%~dp0studio.cmd" goto unzip
set "PYTHONUTF8=1"
pushd "%~dp0"
call windows\find-python.cmd
if not defined STUDIO_PY goto nopython
%STUDIO_PY% -m server.windows start
if errorlevel 1 goto failed
call "%~dp0studio.cmd" %*
if errorlevel 1 goto failed
exit /b 0
:nopython
type windows\no-python.txt
:failed
echo.
pause
exit /b 1
:unzip
echo 압축을 먼저 풀어 주세요. 압축 파일 안에서 바로 누르면 켜지지 않습니다.
echo 압축 파일을 마우스 오른쪽 단추로 누르고 "압축 풀기"를 고른 뒤, 풀린 폴더에서 다시 누르세요.
echo Please extract the zip file first, then run this file from the extracted folder.
goto failed
