@echo off
rem Simplified Maven wrapper (SmartBank). Downloads Apache Maven once into %USERPROFILE%\.m2\wrapper\dists, then runs it.
setlocal
set "BASE=%~dp0"
for /f "tokens=1,* delims==" %%a in ('findstr /b "distributionUrl" "%BASE%.mvn\wrapper\maven-wrapper.properties"') do set "URL=%%b"
for %%f in ("%URL%") do set "ZIP=%%~nxf"
set "NAME=%ZIP:-bin.zip=%"
set "DEST=%USERPROFILE%\.m2\wrapper\dists\%NAME%"
if not exist "%DEST%\%NAME%\bin\mvn.cmd" (
  echo Downloading %NAME% ^(first run only^)...
  if not exist "%DEST%" mkdir "%DEST%"
  powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri '%URL%' -OutFile '%DEST%\maven.zip'; Expand-Archive -Force '%DEST%\maven.zip' '%DEST%'; Remove-Item '%DEST%\maven.zip'"
)
call "%DEST%\%NAME%\bin\mvn.cmd" -f "%BASE%pom.xml" %*
endlocal
