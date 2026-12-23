@echo off
rem 04 - Regression tests (JUnit 5) on the CORRECT implementation: all must pass. Coverage: smartbank-core\target\site\jacoco
cd /d "%~dp0\..\.."
call mvnw.cmd verify
pause
