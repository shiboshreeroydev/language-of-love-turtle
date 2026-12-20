@echo off
cd /d %~dp0
python language_of_love_turtle.py
if errorlevel 1 (
  echo.
  echo Python pawa jayni. python.org theke Python install kore abar try koro.
  pause
)
