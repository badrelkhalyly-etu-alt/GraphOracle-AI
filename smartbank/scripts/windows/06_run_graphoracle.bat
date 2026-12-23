@echo off
rem 06 - Applies the frozen GraphOracle-AI verifier to the demonstration oracles.
rem      On Windows the research execution layer (POSIX process limits) runs inside Docker.
cd /d "%~dp0\..\.."
where docker >nul 2>&1 || goto :nodocker
docker compose run --rm graphoracle || goto :nodocker
echo Reports written to reports\
pause & exit /b 0
:nodocker
echo Docker is not available. Use WSL (wsl ./run_complete_demo.sh) or open the pre-computed reports in reports\
echo (they were produced with the same frozen model; see docs\GUIDE).
pause & exit /b 1
