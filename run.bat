@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
if defined PYTHON_EXE (
  "%PYTHON_EXE%" -m depgraph %*
) else (
  python -m depgraph %*
)
exit /b %errorlevel%
