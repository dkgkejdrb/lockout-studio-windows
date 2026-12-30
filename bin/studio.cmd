@echo off
rem Claude Code and Codex start this one. It has to sit in a subfolder: on Windows they cannot start a program that is directly in the project folder.
call "%~dp0..\studio.cmd" %*
exit /b %errorlevel%
