@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
if defined PYTHON_EXE (
  "%PYTHON_EXE%" -m depgraph %*
) else (
  where py >nul 2>nul
  if not errorlevel 1 (
    py -3 -m depgraph %*
  ) else (
    python -m depgraph %*
  )
)
exit /b %errorlevel%
