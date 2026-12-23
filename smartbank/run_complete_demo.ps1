# Complete demonstration (PowerShell). Same steps as run_complete_demo.bat.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
foreach ($s in "01_check_environment","02_install_dependencies","04_run_correct_tests","05_run_defective_tests","06_run_graphoracle","07_generate_report") {
  Write-Host "=== $s ===" -ForegroundColor Cyan
  & cmd /c "scripts\windows\$s.bat"
}
& cmd /c "scripts\windows\03_start_application.bat correct"
