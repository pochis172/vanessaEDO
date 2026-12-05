# Instalación de VanessaEDO en Windows

Esta guía explica cómo instalar y abrir VanessaEDO desde la memoria USB.

**Tiempo estimado:** 5 minutos. VanessaEDO es una aplicación web local: funciona dentro del navegador, pero no necesita Internet ni envía ningún dato.

---

## ¿Qué contiene la carpeta `02_INSTALADOR`?

| Archivo o carpeta | Para qué sirve |
|---|---|
| `python-3.14.5-amd64.exe` | Instalador oficial de Python (firmado por Python Software Foundation). |
| `tesseract-ocr-w64-setup-5.5.3.exe` | Instalador de Tesseract OCR (versión para Windows de la Universidad de Mannheim). Solo se necesita para el módulo «Ecuación desde imagen». |
| `VanessaEDO\instalar.bat` | Crea el entorno del programa e instala las librerías. Se ejecuta una sola vez. |
| `VanessaEDO\iniciar.bat` | Abre el programa. Se ejecuta cada vez que se quiera usar. |
| `VanessaEDO\paquetes\` | Librerías ya descargadas (SymPy, NumPy, Streamlit, OpenCV, etc.) para instalar sin Internet. |
| `VanessaEDO\requirements.txt` | Lista de librerías y sus versiones. |

---

## ¿Se necesita Internet?

| Situación | ¿Necesita Internet? |
|---|---|
| El computador tiene **Python 3.14**, o se instala el Python incluido en la USB | **No.** Las librerías se instalan desde la carpeta `paquetes`. |
| El computador tiene **otra versión** (3.12, 3.13 o 3.15 en adelante) | **Sí, solo durante la instalación.** Las librerías incluidas son para Python 3.14. `instalar.bat` muestra un aviso: lo recomendado es instalar el Python 3.14.5 incluido; si se continúa con la otra versión, las librerías se descargan de Internet. |
| El computador tiene Python 3.11 o anterior | Debe instalarse el Python incluido en la USB. |
| **Usar el programa** después de instalarlo | **No.** |

---

## Pasos de instalación (una sola vez)

1. **Copie** la carpeta `02_INSTALADOR\VanessaEDO` de la USB a su computador, por ejemplo al Escritorio o a `Documentos`.
   *Puede ejecutarse desde la USB, pero será más lento.*
2. Si el computador **no tiene Python 3.12 o superior**:
   - Haga doble clic en `python-3.14.5-amd64.exe`.
   - En la primera pantalla, **marque la casilla «Add python.exe to PATH»**.
   - Pulse **Install Now** y espere a que termine.
   - *Si no sabe si tiene Python, siga al paso 3: el instalador lo comprueba y se lo indica.*
3. (Opcional, para leer ecuaciones desde imágenes) Haga doble clic en `tesseract-ocr-w64-setup-5.5.3.exe` y acepte las opciones por defecto. Sin Tesseract, todos los demás módulos funcionan igual.
4. Abra la carpeta `VanessaEDO` que copió y haga **doble clic en `instalar.bat`**. El script:
   1. comprueba la versión de Python;
   2. crea el entorno virtual `.venv` dentro de la carpeta;
   3. instala las librerías desde `paquetes` (o desde Internet si hace falta);
   4. verifica que todo quedó instalado.
5. Al final pregunta si desea crear un **acceso directo en el escritorio**. Responda `S` o `N`.

Cuando aparece **«Instalación completada correctamente»**, el programa está listo.

> Si Windows muestra **«Windows protegió su PC»** (SmartScreen), pulse **Más información → Ejecutar de todas formas**. Aparece porque los archivos `.bat` no están firmados digitalmente.

---

## Abrir el programa

1. Haga doble clic en **`iniciar.bat`**, o en el acceso directo **VanessaEDO** del escritorio.
2. Se abre una ventana negra (el servidor) y, a los pocos segundos, el navegador en **http://localhost:8501**.
3. **No cierre la ventana negra** mientras use el programa.

Para **cerrar** el programa, cierre la ventana negra o pulse `Ctrl + C` en ella.

---

## Solución de problemas

| Problema | Solución |
|---|---|
| «No se encontró Python 3.12 o superior» | Instale `python-3.14.5-amd64.exe` marcando **Add python.exe to PATH**. Luego **cierre** la ventana y ejecute `instalar.bat` otra vez. |
| Se instaló Python pero sigue sin encontrarlo | No se marcó «Add python.exe to PATH». Ejecute de nuevo el instalador de Python → **Modify** → marque **Add Python to environment variables**. |
| «[AVISO] Este computador no tiene Python 3.14, sino Python 3.x» | Es un aviso, no un error. Lo recomendado es instalar el Python 3.14.5 incluido y ejecutar `instalar.bat` otra vez (así no se necesita Internet). Si responde `S`, continúa con la otra versión y descarga las librerías de Internet. |
| «No se pudieron instalar las dependencias» | Sin Internet y con otra versión de Python. Instale el Python incluido y ejecute de nuevo `instalar.bat`. |
| «VanessaEDO todavía no está instalado en esta carpeta» | Ejecute primero `instalar.bat` en la misma carpeta. |
| El navegador no se abre solo | Abra el navegador y escriba `http://localhost:8501`. |
| «El puerto 8501 ya está en uso» | VanessaEDO ya está abierto en otra ventana; use esa pestaña del navegador. Si no, reinicie el computador. |
| La página se queda en blanco o dice «Connection error» | La ventana negra se cerró. Ejecute `iniciar.bat` de nuevo. |
| El antivirus bloquea `instalar.bat` | Permita su ejecución. El script solo crea la carpeta `.venv` dentro de VanessaEDO y, si lo autoriza, un acceso directo. |
| «Tesseract OCR no está instalado» en el módulo de imágenes | Instale `tesseract-ocr-w64-setup-5.5.3.exe` y vuelva a abrir el programa. |
| Quiero desinstalar el programa | Borre la carpeta `VanessaEDO` y el acceso directo del escritorio. Python puede desinstalarse desde **Configuración → Aplicaciones**. |

---

## Instalación manual (alternativa)

Si los scripts no pueden ejecutarse, abra PowerShell dentro de la carpeta `VanessaEDO` y escriba:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --find-links paquetes -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Con conexión a Internet, la segunda línea puede ser simplemente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## Requisitos del sistema

- Windows 10 u 11 de 64 bits.
- Unos 800 MB libres: Python, Tesseract y el entorno del programa.
- Un navegador actualizado: Edge, Chrome o Firefox.
