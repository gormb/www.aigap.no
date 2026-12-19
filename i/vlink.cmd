@echo off
cd /d "%~dp0"
python vlink.py status "..\i\v*.*"
pause
python vlink_dl_get.py "..\i" "\v*.*"
pause
python vlink.py update "..\i\v*.*"
