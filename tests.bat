@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
if defined PYTHON_EXE (
  "%PYTHON_EXE%" -m unittest discover -s tests -v
) else (
  where py >nul 2>nul
  if not errorlevel 1 (
    py -3 -m unittest discover -s tests -v
  ) else (
    python -m unittest discover -s tests -v
  )
)
exit /b %errorlevel%
