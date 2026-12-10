@echo off
py -3 "%~dp0gda_fleet_update.py" %*
exit /b %errorlevel%
