@echo off
chcp 65001 >nul
title RDKit RMSD
echo ==================================================
echo   RDKit RMSD  :  Vina pose1  vs  crystal ligand
echo ==================================================
echo.
cd /d "%~dp0.."
call "D:\Miniconda3\Scripts\activate.bat" drylab
if errorlevel 1 goto fail
python "prep\rmsd_rdkit.py"
echo.
echo --------------------------------------------------
pause >nul
exit /b 0
:fail
echo.
echo [ERROR] could not activate the drylab environment.
pause
exit /b 1
