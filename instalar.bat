@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion
title Instalación de VanessaEDO
cd /d "%~dp0"

echo ============================================================
echo   VANESSAEDO - Instalación
echo ============================================================
echo.

rem ---------- 1. Buscar Python 3.12 o superior ----------
set "PYTHON="
for %%P in (python py) do (
    if not defined PYTHON (
        %%P -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
        if !errorlevel! == 0 set "PYTHON=%%P"
    )
)

if not defined PYTHON (
    echo [ERROR] No se encontró Python 3.12 o superior en este computador.
    echo.
    set "INSTALADOR_PY="
    for %%F in ("%~dp0python-*-amd64.exe" "%~dp0..\python-*-amd64.exe") do if exist "%%~F" set "INSTALADOR_PY=%%~fF"
    if defined INSTALADOR_PY (
        echo Se incluye el instalador oficial de Python:
        echo   !INSTALADOR_PY!
        echo.
        echo IMPORTANTE: en la primera pantalla marque la casilla
        echo   "Add python.exe to PATH"   y luego pulse "Install Now".
        echo.
        choice /C SN /M "¿Desea abrir ahora el instalador de Python"
        if !errorlevel! == 1 start "" "!INSTALADOR_PY!"
        echo.
        echo Cuando termine la instalación de Python, CIERRE esta ventana
        echo y vuelva a ejecutar instalar.bat.
    ) else (
        echo Descargue Python desde https://www.python.org/downloads/
        echo y marque "Add python.exe to PATH" durante la instalación.
    )
    echo.
    pause
    exit /b 1
)

for /f "delims=" %%V in ('%PYTHON% -c "import sys; print(sys.version.split()[0])"') do set "VERSION_PY=%%V"
echo [1/4] Python encontrado: versión %VERSION_PY%

rem ---------- 2. Crear el entorno virtual ----------
if exist ".venv\Scripts\python.exe" (
    echo [2/4] El entorno virtual .venv ya existe; se reutiliza.
) else (
    echo [2/4] Creando el entorno virtual .venv ...
    %PYTHON% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
)

set "VENV_PY=.venv\Scripts\python.exe"

rem ---------- 3. Instalar dependencias ----------
set "INSTALADO="
if exist "paquetes\" (
    echo [3/4] Instalando dependencias desde la carpeta "paquetes" ^(sin Internet^) ...
    "%VENV_PY%" -m pip install --no-index --find-links paquetes -r requirements.txt --disable-pip-version-check
    if !errorlevel! == 0 (
        set "INSTALADO=1"
    ) else (
        echo.
        echo [AVISO] Los paquetes incluidos no corresponden a esta versión de Python.
        echo         Se intentará descargarlos desde Internet.
    )
)
if not defined INSTALADO (
    echo [3/4] Instalando dependencias desde Internet ^(requiere conexión^) ...
    "%VENV_PY%" -m pip install -r requirements.txt --disable-pip-version-check
    if errorlevel 1 (
        echo.
        echo [ERROR] No se pudieron instalar las dependencias.
        echo         Revise la conexión a Internet o consulte README_INSTALACION.md.
        pause
        exit /b 1
    )
)

rem ---------- 4. Verificar ----------
echo [4/4] Verificando la instalación ...
"%VENV_PY%" -c "import streamlit, sympy, numpy, pandas, plotly, matplotlib, PIL, cv2, pytesseract; print('       streamlit', streamlit.__version__, '| sympy', sympy.__version__, '| numpy', numpy.__version__)"
if errorlevel 1 (
    echo [ERROR] Alguna librería no se instaló correctamente.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   Instalación completada correctamente.
echo ============================================================
echo.

if /I "%~1"=="/sin-preguntas" goto :fin

choice /C SN /M "¿Desea crear un acceso directo a VanessaEDO en el escritorio"
if !errorlevel! == 1 (
    powershell -NoProfile -ExecutionPolicy Bypass -Command ^
      "$e=[Environment]::GetFolderPath('Desktop'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $e 'VanessaEDO.lnk')); $s.TargetPath='%~dp0iniciar.bat'; $s.WorkingDirectory='%~dp0'; $s.Description='Iniciar VanessaEDO'; $s.Save()"
    echo Acceso directo creado en el escritorio.
)
echo.
echo Para abrir el programa haga doble clic en iniciar.bat
echo (o en el acceso directo VanessaEDO del escritorio).
echo.
pause

:fin
exit /b 0
