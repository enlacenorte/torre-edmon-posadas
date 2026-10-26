@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

rem ---------------------------------------------------------------
rem  Genera el still del living con gemini-3-pro-image
rem  usando el par control+depth de la boveda (no captura el visor).
rem  Doble clic. Se puede arrastrar argumentos extra: --tam 1K etc.
rem ---------------------------------------------------------------

set "PY=C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
set "VAULT=D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana\Edificio Edmond"
set "REF=%VAULT%\control_base_living_frente.png"
set "DEPTH=%VAULT%\control_depth_living_frente.png"

if not exist "%PY%" (
    echo [error] No encuentro el Python del runtime:
    echo         %PY%
    echo.
    pause
    exit /b 1
)

if not exist "%REF%" (
    echo [error] No encuentro la referencia de geometria:
    echo         %REF%
    echo.
    pause
    exit /b 1
)

if "%GEMINI_API_KEY%"=="" (
    echo [aviso] GEMINI_API_KEY no esta definida en este entorno.
    set /p GEMINI_API_KEY= Pegala aca y Enter: 
)

echo.
echo Generando still del living...
echo.

"%PY%" "herramientas\still_living.py" --generar --ref "%REF%" --depth "%DEPTH%" %*

echo.
echo ---------------------------------------------------------------
echo Si salio bien, la imagen esta en web\stills\living_vN.png
echo ---------------------------------------------------------------
pause
