@echo off
rem 03 - Starts SmartBank on http://localhost:8080  (argument: correct [default] or defective)
cd /d "%~dp0\..\.."
set "PROFILE=%1"
if "%PROFILE%"=="" set "PROFILE=correct"
if /i "%PROFILE%"=="defective" (set "MVNP=-Pdefective") else (set "MVNP=")
call mvnw.cmd -q %MVNP% -DskipTests install || exit /b 1
start "SmartBank" cmd /c "cd smartbank-app && ..\mvnw.cmd -q %MVNP% spring-boot:run -Dspring-boot.run.profiles=%PROFILE%"
echo Starting SmartBank (%PROFILE%)... open http://localhost:8080 in about 20 seconds.
timeout /t 20 >nul
start http://localhost:8080
