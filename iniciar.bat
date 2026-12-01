@echo off
chcp 65001 >nul
setlocal EnableExtensions
title VanessaEDO
cd /d "%~dp0"

set "PUERTO=8501"
set "URL=http://localhost:%PUERTO%"

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] VanessaEDO todavía no está instalado en esta carpeta.
    echo         Ejecute primero instalar.bat
    echo.
    pause
    exit /b 1
)

rem Si el puerto ya está en uso, lo más probable es que VanessaEDO ya esté abierto.
netstat -ano | findstr /R /C:"127.0.0.1:%PUERTO% .*LISTENING" /C:"0.0.0.0:%PUERTO% .*LISTENING" /C:"\[::\]:%PUERTO% .*LISTENING" >nul
if not errorlevel 1 (
    echo El puerto %PUERTO% ya está en uso: VanessaEDO probablemente ya está abierto.
    echo Se abrirá el navegador en %URL%
    start "" "%URL%"
    timeout /t 5 >nul
    exit /b 0
)

echo ============================================================
echo   VANESSAEDO
echo   La aplicación se abrirá en el navegador: %URL%
echo.
echo   NO cierre esta ventana mientras use el programa.
echo   Para terminar, cierre esta ventana o pulse Ctrl + C.
echo ============================================================
echo.

rem Abre el navegador cuando el servidor responde (máximo 60 segundos).
if /I not "%~1"=="/sin-navegador" (
    start "" /b powershell -NoProfile -WindowStyle Hidden -Command ^
      "for($i=0;$i -lt 60;$i++){ try { Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:%PUERTO%/_stcore/health' -TimeoutSec 5 | Out-Null; Start-Process '%URL%'; break } catch { Start-Sleep -Seconds 1 } }"
)

".venv\Scripts\python.exe" -m streamlit run app.py --server.port %PUERTO% --server.address localhost --server.headless true --browser.gatherUsageStats false

echo.
echo VanessaEDO se ha detenido.
pause
