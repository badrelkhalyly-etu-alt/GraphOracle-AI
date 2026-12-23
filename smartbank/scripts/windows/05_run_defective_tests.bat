@echo off
rem 05 - The same regression tests on the DEFECTIVE implementation: failures are EXPECTED (they reveal the defects).
cd /d "%~dp0\..\.."
call mvnw.cmd -Pdefective -pl smartbank-core test -Dmaven.test.failure.ignore=true
echo.
echo Failures above are expected: they reveal the documented defects (defects\DEFECTS.md).
pause
