@echo off
rem Complete demonstration on Windows: check, install (first run), tests, GraphOracle-AI, reports, application.
cd /d "%~dp0"
call scripts\windows\01_check_environment.bat
call scripts\windows\02_install_dependencies.bat
call scripts\windows\04_run_correct_tests.bat
call scripts\windows\05_run_defective_tests.bat
call scripts\windows\06_run_graphoracle.bat
call scripts\windows\07_generate_report.bat
call scripts\windows\03_start_application.bat correct
