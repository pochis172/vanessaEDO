@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion
title Instalación de VanessaEDO
cd /d "%~dp0"

echo ============================================================
echo   VANESSAEDO - Instalación
echo ============================================================
echo.

set "SIN_PREGUNTAS="
if /I "%~1"=="/sin-preguntas" set "SIN_PREGUNTAS=1"

rem Instalador de Python incluido (en esta carpeta o en la de arriba).
set "INSTALADOR_PY="
for %%F in ("%~dp0python-3.14*-amd64.exe" "%~dp0..\python-3.14*-amd64.exe") do if exist "%%~F" set "INSTALADOR_PY=%%~fF"

rem ------------------------------------------------------------
rem 1. Buscar Python. Se prefiere SIEMPRE Python 3.14, porque las
rem    librerías de la carpeta "paquetes" son para esa versión y así
rem    la instalación no necesita Internet.
rem      a) py -3.14
rem      b) C:\Python314\python.exe
rem      c) %LocalAppData%\Programs\Python\Python314\python.exe
rem      d) %ProgramFiles%\Python314\python.exe
rem      e) python o py del PATH (otra versión, 3.12 o superior)
rem ------------------------------------------------------------
set "PYTHON="

py -3.14 -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 14) else 1)" >nul 2>&1
if !errorlevel! == 0 (
    for /f "delims=" %%E in ('py -3.14 -c "import sys; print(sys.executable)"') do set "PYTHON=%%E"
)

for %%R in ("C:\Python314\python.exe" "%LocalAppData%\Programs\Python\Python314\python.exe" "%ProgramFiles%\Python314\python.exe") do (
    if not defined PYTHON if exist "%%~R" (
        "%%~R" -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 14) else 1)" >nul 2>&1
        if !errorlevel! == 0 set "PYTHON=%%~R"
    )
)

if not defined PYTHON (
    for %%P in (python py) do (
        if not defined PYTHON (
            %%P -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
            if !errorlevel! == 0 (
                for /f "delims=" %%E in ('%%P -c "import sys; print(sys.executable)"') do set "PYTHON=%%E"
            )
        )
    )
)

if not defined PYTHON (
    echo [ERROR] No se encontró Python 3.12 o superior en este computador.
    echo.
    if defined INSTALADOR_PY (
        echo Se incluye el instalador oficial de Python 3.14.5:
        echo   !INSTALADOR_PY!
        echo.
        echo IMPORTANTE: en la primera pantalla marque la casilla
        echo   "Add python.exe to PATH"   y luego pulse "Install Now".
        echo.
        if not defined SIN_PREGUNTAS (
            choice /C SN /M "¿Desea abrir ahora el instalador de Python"
            if !errorlevel! == 1 start "" "!INSTALADOR_PY!"
        )
        echo.
        echo Cuando termine la instalación de Python, CIERRE esta ventana
        echo y vuelva a ejecutar instalar.bat.
    ) else (
        echo Instale Python 3.14 desde https://www.python.org/downloads/
        echo y marque "Add python.exe to PATH" durante la instalación.
    )
    echo.
    if not defined SIN_PREGUNTAS pause
    exit /b 1
)

for /f "delims=" %%V in ('call "!PYTHON!" -c "import sys; print(sys.version.split()[0])"') do set "VERSION_PY=%%V"
for /f "delims=" %%V in ('call "!PYTHON!" -c "import sys; print(*sys.version_info[:2], sep='.')"') do set "SERIE_PY=%%V"
echo [1/4] Python encontrado: versión !VERSION_PY!
echo       !PYTHON!

set "ES_314="
if "!SERIE_PY!"=="3.14" set "ES_314=1"

if not defined ES_314 (
    echo.
    echo [AVISO] Este computador no tiene Python 3.14, sino Python !SERIE_PY!.
    echo         Las librerías incluidas en la carpeta "paquetes" son para
    echo         Python 3.14, así que con Python !SERIE_PY! se necesita INTERNET
    echo         para descargarlas, y con versiones nuevas ^(3.15 o posterior^)
    echo         algunas librerías pueden no estar disponibles todavía.
    echo.
    echo         RECOMENDADO: instale el Python 3.14.5 incluido
    echo         ^(python-3.14.5-amd64.exe, marcando "Add python.exe to PATH"^)
    echo         y vuelva a ejecutar instalar.bat: así no se necesita Internet.
    echo.
    if not defined SIN_PREGUNTAS (
        choice /C SN /M "¿Desea continuar con Python !SERIE_PY! usando Internet"
        if !errorlevel! == 2 (
            if defined INSTALADOR_PY (
                choice /C SN /M "¿Desea abrir ahora el instalador de Python 3.14.5"
                if !errorlevel! == 1 start "" "!INSTALADOR_PY!"
                echo.
                echo Cuando termine la instalación de Python, vuelva a ejecutar instalar.bat.
            )
            echo.
            pause
            exit /b 1
        )
    )
)

rem ------------------------------------------------------------
rem 2. Entorno virtual. Si ya existe pero está incompleto, dañado o
rem    fue creado con otra versión de Python, se borra y se crea de
rem    nuevo (reutilizar un .venv dañado hacía fallar la instalación).
rem ------------------------------------------------------------
set "VENV_PY=.venv\Scripts\python.exe"
set "VENV_VALIDO="

if exist ".venv\" (
    if exist "%VENV_PY%" if exist ".venv\pyvenv.cfg" (
        set "SERIE_VENV="
        for /f "delims=" %%V in ('call "%VENV_PY%" -c "import sys; print(*sys.version_info[:2], sep='.')" 2^>nul') do set "SERIE_VENV=%%V"
        if "!SERIE_VENV!"=="!SERIE_PY!" (
            "%VENV_PY%" -m pip --version >nul 2>&1
            if !errorlevel! == 0 set "VENV_VALIDO=1"
        )
    )
    if defined VENV_VALIDO (
        echo [2/4] El entorno virtual .venv ya existe y es válido ^(Python !SERIE_PY!^); se reutiliza.
    ) else (
        echo [2/4] El entorno virtual .venv está incompleto o es de otra versión de Python.
        echo       Se borra y se crea de nuevo ...
        rmdir /s /q ".venv" 2>nul
        if exist ".venv\" (
            echo [ERROR] No se pudo borrar la carpeta .venv. Cierre VanessaEDO
            echo         ^(la ventana negra de iniciar.bat^) y vuelva a intentarlo.
            if not defined SIN_PREGUNTAS pause
            exit /b 1
        )
    )
)

if not defined VENV_VALIDO (
    echo [2/4] Creando el entorno virtual .venv con Python !SERIE_PY! ...
    "!PYTHON!" -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual.
        if not defined SIN_PREGUNTAS pause
        exit /b 1
    )
    if not exist "%VENV_PY%" (
        echo [ERROR] No se pudo crear el entorno virtual.
        if not defined SIN_PREGUNTAS pause
        exit /b 1
    )
)

rem ------------------------------------------------------------
rem 3. Instalar las dependencias
rem ------------------------------------------------------------
set "INSTALADO="
if defined ES_314 if exist "paquetes\" (
    echo [3/4] Instalando dependencias desde la carpeta "paquetes" ^(sin Internet^) ...
    echo       Este paso tarda entre uno y tres minutos. Espere, por favor.
    "%VENV_PY%" -m pip install -q --no-index --find-links paquetes -r requirements.txt --disable-pip-version-check
    if !errorlevel! == 0 (
        set "INSTALADO=1"
    ) else (
        echo.
        echo [AVISO] No se pudo instalar desde la carpeta "paquetes".
        echo         Se intentará descargar las librerías desde Internet.
    )
)
if not defined INSTALADO (
    echo [3/4] Instalando dependencias desde Internet ^(requiere conexión^) ...
    echo       Este paso tarda varios minutos. Espere, por favor.
    "%VENV_PY%" -m pip install -q -r requirements.txt --disable-pip-version-check
    if errorlevel 1 (
        echo.
        echo [ERROR] No se pudieron instalar las dependencias.
        echo         - Revise la conexión a Internet, o
        echo         - instale el Python 3.14.5 incluido ^(python-3.14.5-amd64.exe^)
        echo           y vuelva a ejecutar instalar.bat: con Python 3.14 la
        echo           instalación no necesita Internet.
        echo         Más información en la Guía de instalación.
        if not defined SIN_PREGUNTAS pause
        exit /b 1
    )
)

rem ------------------------------------------------------------
rem 4. Verificar
rem ------------------------------------------------------------
echo [4/4] Verificando la instalación ...
"%VENV_PY%" -c "import streamlit, sympy, numpy, pandas, plotly, matplotlib, PIL, cv2, pytesseract; print('       streamlit', streamlit.__version__, '| sympy', sympy.__version__, '| numpy', numpy.__version__)"
if errorlevel 1 (
    echo [ERROR] Alguna librería no se instaló correctamente.
    if not defined SIN_PREGUNTAS pause
    exit /b 1
)

echo.
echo ============================================================
echo   Instalación completada correctamente.
echo ============================================================
echo.

if defined SIN_PREGUNTAS goto :fin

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
