@echo off
setlocal
cd /d "%~dp0"
if exist "build\flask.png" (
  start "" "build\flask.png"
  start "" "build\requests.png"
  start "" "build\build.png"
) else (
  call run.bat --package requests --output build/requests
  call run.bat --package flask --output build/flask
  call run.bat --package build --output build/build
)
