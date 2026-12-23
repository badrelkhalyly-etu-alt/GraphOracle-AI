@echo off
rem 07 - Opens the interactive evidence viewer and the CSV reports.
cd /d "%~dp0\..\.."
if exist reports\graphoracle_viewer_defective.html (start "" reports\graphoracle_viewer_defective.html) else (echo Run 06 first.)
if exist reports\verification_defective.csv start "" reports\verification_defective.csv
