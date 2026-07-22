@echo off
setlocal
set ROOT_DIR=%~dp0
set SRC_DIR=%ROOT_DIR%src
set BUILD_DIR=%ROOT_DIR%build
if not exist "%BUILD_DIR%" mkdir "%BUILD_DIR%"
for /R "%SRC_DIR%" %%f in (*.java) do javac -d "%BUILD_DIR%" "%%f"
