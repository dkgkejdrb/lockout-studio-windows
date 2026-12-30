@echo off
rem Finds Python 3.9 or newer and puts the command in STUDIO_PY. Installs nothing.
set "STUDIO_PY="
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
call :try py -3
call :try python
call :try python3
for /d %%d in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do if exist "%%~d\python.exe" call :try "%%~d\python.exe"
exit /b 0
:try
if defined STUDIO_PY exit /b 0
%* -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if not "%errorlevel%"=="0" exit /b 0
set STUDIO_PY=%*
exit /b 0
