@echo off
rem 02 - First run only (needs Internet): Maven + Java libraries, Python environment, GraphOracle-AI repository.
cd /d "%~dp0\..\.."
echo [1/3] Java libraries (Maven, first run downloads about 150 MB)...
call mvnw.cmd -q -DskipTests install || goto :err
echo [2/3] Python virtual environment...
if not exist .venv python -m venv .venv || goto :err
call .venv\Scripts\python -m pip install -q -r graphoracle-bridge\requirements.txt || goto :err
echo [3/3] GraphOracle-AI repository (frozen model)...
if exist ..\campaign\models\FROZEN_S3.json (echo Using the enclosing GraphOracle-AI repository. & goto :done)
if not exist ..\GraphOracle-AI git clone -q https://github.com/badrelkhalyly-etu-alt/GraphOracle-AI.git ..\GraphOracle-AI || goto :err
git -C ..\GraphOracle-AI checkout -q c1d38cfd22d72e437868ae2e2ae872412d0a8c74
:done
echo Done. Later runs work offline.
pause & exit /b 0
:err
echo ERROR - see docs\INSTALL_FR.md, chapter "Resolution des problemes".
pause & exit /b 1
