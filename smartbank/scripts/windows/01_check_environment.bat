@echo off
rem 01 - Checks Java 17+, Python 3.11+, Git and Docker. Nothing is installed or changed.
echo === SmartBank environment check ===
where java >nul 2>&1 && (java -version 2>&1 | findstr /i "version") || echo [MISSING] Java 17 or newer - see docs\INSTALL_FR.md
where python >nul 2>&1 && python --version || echo [MISSING] Python 3.11 or newer - see docs\INSTALL_FR.md
where git >nul 2>&1 && git --version || echo [MISSING] Git - needed once to download GraphOracle-AI
where docker >nul 2>&1 && docker --version || echo [OPTIONAL] Docker not found - needed only for 06 on Windows
echo.
echo Java must report version 17 or higher. If anything is missing, follow docs\INSTALL_FR.md (or INSTALL_EN.md).
pause
