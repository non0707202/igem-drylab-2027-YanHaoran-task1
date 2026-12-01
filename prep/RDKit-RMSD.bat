@echo off
chcp 65001 >nul
title RDKit RMSD
echo ==================================================
echo   RDKit RMSD  :  Vina pose1  vs  crystal ligand
echo ==================================================
echo.
cd /d "%~dp0.."

rem Use the "drylab" conda environment when conda is available on PATH.
rem If conda is missing, fall back to whatever "python" is on PATH -- the script
rem only needs RDKit and works with any environment that has it installed.
where conda >nul 2>nul
if not errorlevel 1 (
    call conda activate drylab 2>nul
)

python "prep\rmsd_rdkit.py"
if errorlevel 1 goto fail

echo.
echo --------------------------------------------------
pause >nul
exit /b 0

:fail
echo.
echo [ERROR] Could not run the RMSD script.
echo         1) make sure Python with RDKit is available
echo         2) or activate the environment first:  conda activate drylab
echo         3) then run:  python prep\rmsd_rdkit.py
pause
exit /b 1
