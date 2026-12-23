@echo off
rem 08 - Stops SmartBank (the window titled "SmartBank") and any Docker service of this project.
taskkill /fi "WINDOWTITLE eq SmartBank*" /t /f >nul 2>&1
cd /d "%~dp0\..\.."
where docker >nul 2>&1 && docker compose down >nul 2>&1
echo SmartBank stopped.
