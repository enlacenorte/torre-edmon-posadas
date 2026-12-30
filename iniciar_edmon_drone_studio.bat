@echo off
title Torre Edmon - Visor Maestro 3D Integral V155
cd /d "c:\Proyecto Antigravity Edmon\visor_maestro_edmon"
echo ============================================================
echo   TORRE EDMON · VISOR 3D INTEGRAL V155 (Three.js + Meshopt)
echo   URL local: http://127.0.0.1:4177/visor/
echo ============================================================
start "" cmd /c "timeout /t 1 /nobreak >nul && start http://127.0.0.1:4177/visor/"
node "%cd%\tools\servir_visor.mjs" 4177
pause
