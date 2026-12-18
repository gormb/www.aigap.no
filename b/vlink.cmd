@echo off
cd /d "%~dp0"
python vlink.py status "..\i\v*.*"
pause
python vlink.py update "..\i\v*.*"
