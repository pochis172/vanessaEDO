
"""
LECTOR DE ECUACIONES MEDIANTE OCR
Proyecto: VanessaEDO

Permite:
- Localizar Tesseract OCR.
- Abrir y validar imágenes.
- Preprocesar fotografías de ecuaciones.
- Generar variantes de imagen para mejorar el reconocimiento.
- Reconocer texto matemático con Tesseract.
- Normalizar símbolos y caracteres.
- Evaluar la calidad aproximada de las transcripciones.

IMPORTANTE:
El OCR reconoce caracteres, pero no garantiza que la ecuación
matemática sea correcta. El usuario debe revisar el resultado
antes de enviarlo al motor de resolución de VanessaEDO.
"""

import os
import re
import shutil

import cv2
import numpy as np
import pytesseract

from PIL import Image, ImageOps, UnidentifiedImageError


# ============================================================
# CONFIGURACIÓN
# ============================================================

ESCALA_OCR = 4
MAXIMO_PIXELES = 25_000_000

CONFIGURACIONES_TESSERACT = [
    "--oem 3 --psm 6",
    "--oem 3 --psm 7",
    "--oem 3 --psm 11",
    "--oem 3 --psm 13",
]


# ============================================================
# CONFIGURAR TESSERACT
# ============================================================

def configurar_tesseract():
    """
    Busca Tesseract OCR en el computador.

    Primero consulta el PATH del sistema y después
    comprueba las rutas habituales de Windows.

    Retorna:
        Ruta del ejecutable si se encuentra.
        None si no está instalado o no se localiza.
    """

    rutas_posibles = [
        shutil.which("tesseract"),
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]

    for ruta in rutas_posibles:

        if not ruta:
            continue

        if not os.path.isfile(ruta):
            continue

        pytesseract.pytesseract.tesseract_cmd = ruta

        try:
            pytesseract.get_tesseract_version()
            return ruta

        except Exception:
            continue

    return None


# ============================================================
# VALIDAR Y ABRIR IMAGEN
# ============================================================

def _abrir_imagen(archivo):
    """
    Abre una imagen recibida desde Streamlit o desde un archivo.

    Convierte la imagen a RGB y corrige su orientación
    cuando existen metadatos EXIF.

    Comprueba:
        - Que se haya recibido una imagen.
        - Que el formato sea legible.
        - Que sus dimensiones sean válidas.
        - Que no supere el límite de píxeles permitido.

    Retorna:
        Imagen PIL en formato RGB.
    """

    if archivo is None:
        raise ValueError(
            "No se recibió ninguna imagen."
        )

    try:
        if hasattr(archivo, "seek"):
            archivo.seek(0)

        imagen = Image.open(archivo)

        # Comprobar dimensiones antes de cargar completamente.
        ancho, alto = imagen.size

        if ancho <= 0 or alto <= 0:
            raise ValueError(
                "La imagen tiene dimensiones inválidas."
            )

        if ancho * alto > MAXIMO_PIXELES:
            raise ValueError(
                "La imagen es demasiado grande. "
                "Utiliza una imagen con menos de "
                f"{MAXIMO_PIXELES:,} píxeles."
            )

        imagen = ImageOps.exif_transpose(imagen)
        imagen.load()
        imagen = imagen.convert("RGB")

        return imagen

    except ValueError:
        raise

    except (UnidentifiedImageError, OSError, SyntaxError) as error:
        raise ValueError(
            "No fue posible abrir la imagen. "
            "Comprueba que sea un archivo PNG, JPG o JPEG válido."
        ) from error

    except Exception as error:
        raise ValueError(
            "Ocurrió un problema al procesar la imagen."
        ) from error

    finally:
        if hasattr(archivo, "seek"):
            try:
                archivo.seek(0)
            except Exception:
                pass


# ============================================================
# VALIDAR IMAGEN NUMÉRICA
# ============================================================

def _validar_imagen_array(imagen):
    """
    Comprueba que una imagen de OpenCV sea válida.
    """

    if imagen is None:
        raise ValueError(
            "No se recibió una imagen para procesar."
        )

    imagen = np.asarray(imagen)

    if imagen.ndim not in (2, 3):
        raise ValueError(
            "La imagen tiene una estructura no válida."
        )

    if imagen.size == 0:
        raise ValueError(
            "La imagen está vacía."
        )

    if not np.all(np.isfinite(imagen)):
        raise ValueError(
            "La imagen contiene valores no válidos."
        )

    return imagen


# ============================================================
# PREPROCESAMIENTO PRINCIPAL
# ============================================================

def preprocesar_imagen(archivo):
    """
    Prepara una imagen para mejorar el reconocimiento OCR.

    Procedimiento:
        1. Abrir la imagen.
        2. Convertir a escala de grises.
        3. Ampliar la imagen.
        4. Mejorar el contraste.
        5. Reducir el ruido.
        6. Aplicar binarización Otsu.
        7. Garantizar texto oscuro sobre fondo claro.

    Retorna:
        imagen_original: imagen PIL RGB.
        imagen_procesada: imagen binaria de OpenCV.
    """

    imagen_original = _abrir_imagen(archivo)

    imagen_array = np.array(
        imagen_original,
        dtype=np.uint8,
    )

    # --------------------------------------------------------
    # 1. ESCALA DE GRISES
    # --------------------------------------------------------

    gris = cv2.cvtColor(
        imagen_array,
        cv2.COLOR_RGB2GRAY,
    )

    # --------------------------------------------------------
    # 2. AUMENTAR TAMAÑO
    # --------------------------------------------------------

    gris = cv2.resize(
        gris,
        None,
        fx=ESCALA_OCR,
        fy=ESCALA_OCR,
        interpolation=cv2.INTER_CUBIC,
    )

    # --------------------------------------------------------
    # 3. MEJORAR CONTRASTE
    # --------------------------------------------------------

    contraste = cv2.convertScaleAbs(
        gris,
        alpha=1.5,
        beta=0,
    )

    # --------------------------------------------------------
    # 4. REDUCIR RUIDO
    # --------------------------------------------------------

    suavizada = cv2.GaussianBlur(
        contraste,
        (3, 3),
        0,
    )

    # --------------------------------------------------------
    # 5. BINARIZACIÓN OTSU
    # --------------------------------------------------------

    procesada = cv2.threshold(
        suavizada,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )[1]

    # --------------------------------------------------------
    # 6. TEXTO OSCURO SOBRE FONDO BLANCO
    # --------------------------------------------------------

    if np.mean(procesada) < 127:
        procesada = cv2.bitwise_not(procesada)

    return (
        imagen_original,
        procesada,
    )


# ============================================================
# COMPATIBILIDAD CON EL APP ACTUAL
# ============================================================

def preparar_imagen(archivo):
    """
    Alias de compatibilidad.

    Mantiene funcionando el código existente de app.py
    que utiliza preparar_imagen().
    """

    return preprocesar_imagen(archivo)


# ============================================================
# GENERAR VARIANTES PARA OCR
# ============================================================

def generar_variantes_ocr(archivo):
    """
    Genera varias versiones de una imagen para mejorar
    las posibilidades de reconocimiento de Tesseract.

    Variantes:
        1. Escala de grises.
        2. Contraste mejorado.
        3. Binarización Otsu.
        4. Binarización adaptativa.

    Retorna:
        imagen_original.
        Lista de variantes procesadas.
    """

    imagen_original = _abrir_imagen(archivo)

    imagen_array = np.array(
        imagen_original,
        dtype=np.uint8,
    )

    gris = cv2.cvtColor(
        imagen_array,
        cv2.COLOR_RGB2GRAY,
    )

    # --------------------------------------------------------
    # AMPLIAR IMAGEN
    # --------------------------------------------------------

    gris = cv2.resize(
        gris,
        None,
        fx=ESCALA_OCR,
        fy=ESCALA_OCR,
        interpolation=cv2.INTER_CUBIC,
    )

    # --------------------------------------------------------
    # CONTRASTE
    # --------------------------------------------------------

    contraste = cv2.convertScaleAbs(
        gris,
        alpha=1.5,
        beta=0,
    )

    # --------------------------------------------------------
    # SUAVIZADO
    # --------------------------------------------------------

    suavizada = cv2.GaussianBlur(
        contraste,
        (3, 3),
        0,
    )

    # --------------------------------------------------------
    # OTSU
    # --------------------------------------------------------

    otsu = cv2.threshold(
        suavizada,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )[1]

    # --------------------------------------------------------
    # UMBRAL ADAPTATIVO
    # --------------------------------------------------------

    adaptativa = cv2.adaptiveThreshold(
        contraste,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        41,
        11,
    )

    variantes = [
        gris,
        contraste,
        otsu,
        adaptativa,
    ]

    variantes_finales = []

    for variante in variantes:

        variante = np.asarray(
            variante,
            dtype=np.uint8,
        )

        if np.mean(variante) < 127:
            variante = cv2.bitwise_not(variante)

        variantes_finales.append(variante)

    return (
        imagen_original,
        variantes_finales,
    )


# ============================================================
# COMPATIBILIDAD CON NOMBRE ANTERIOR
# ============================================================

def preparar_variantes(archivo):
    """
    Alias para mantener compatibilidad con código anterior.
    """

    return generar_variantes_ocr(archivo)


# ============================================================
# NORMALIZAR TEXTO OCR
# ============================================================

def normalizar_texto_ocr(texto):
    """
    Normaliza caracteres y espacios producidos por OCR.

    IMPORTANTE:
    Esta función no intenta adivinar ni corregir
    automáticamente una ecuación matemática.

    Únicamente realiza sustituciones de caracteres
    visualmente equivalentes.
    """

    if texto is None:
        return ""

    texto = str(texto)

    # --------------------------------------------------------
    # CARACTERES MATEMÁTICOS EQUIVALENTES
    # --------------------------------------------------------

    reemplazos = {
        "×": "*",
        "·": "*",
        "∙": "*",
        "•": "*",

        "−": "-",
        "–": "-",
        "—": "-",

        "÷": "/",

        "²": "^2",
        "³": "^3",
    }

    for original, reemplazo in reemplazos.items():
        texto = texto.replace(
            original,
            reemplazo,
        )

    # --------------------------------------------------------
    # LIMPIAR ESPACIOS Y SALTOS DE LÍNEA
    # --------------------------------------------------------

    lineas = []

    for linea in texto.splitlines():

        linea = re.sub(
            r"\s+",
            " ",
            linea,
        ).strip()

        if linea:
            lineas.append(linea)

    texto = " ".join(lineas)

    # --------------------------------------------------------
    # NORMALIZAR DIFERENCIALES
    # --------------------------------------------------------

    texto = re.sub(
        r"\bd\s+y\b",
        "dy",
        texto,
        flags=re.IGNORECASE,
    )

    texto = re.sub(
        r"\bd\s+x\b",
        "dx",
        texto,
        flags=re.IGNORECASE,
    )

    # --------------------------------------------------------
    # NORMALIZAR dy / dx
    # --------------------------------------------------------

    texto = re.sub(
        r"\bdy\s*/\s*dx\b",
        "dy/dx",
        texto,
        flags=re.IGNORECASE,
    )

    # --------------------------------------------------------
    # ESPACIOS ALREDEDOR DE OPERADORES
    # --------------------------------------------------------

    texto = re.sub(
        r"\s*=\s*",
        " = ",
        texto,
    )

    texto = re.sub(
        r"\s*\+\s*",
        " + ",
        texto,
    )

    texto = re.sub(
        r"\s*-\s*",
        " - ",
        texto,
    )

    texto = re.sub(
        r"\s*\*\s*",
        " * ",
        texto,
    )

    texto = re.sub(
        r"\s*/\s*",
        "/",
        texto,
    )

    # --------------------------------------------------------
    # LETRA O CONFUNDIDA CON CERO: «= O» al final → «= 0»
    # --------------------------------------------------------

    texto = re.sub(r"=\s*[Oo]\s*$", "= 0", texto)

    # --------------------------------------------------------
    # LIMPIEZA FINAL
    # --------------------------------------------------------

    texto = re.sub(
        r"\s+",
        " ",
        texto,
    ).strip()

    return texto


# ============================================================
# COMPATIBILIDAD CON NOMBRE ANTERIOR
# ============================================================

def normalizar_ocr(texto):
    """
    Alias para mantener compatibilidad con código anterior.
    """

    return normalizar_texto_ocr(texto)


# ============================================================
# EVALUAR CALIDAD DE UNA TRANSCRIPCIÓN
# ============================================================

def evaluar_resultado_ocr(texto):
    """
    Asigna un puntaje aproximado a una transcripción OCR.

    El puntaje ayuda a seleccionar cuál de las lecturas
    contiene más elementos propios de una expresión matemática.

    IMPORTANTE:
    El puntaje no garantiza que la ecuación sea correcta.
    """

    if not texto:
        return -1000

    compacto = texto.replace(
        " ",
        "",
    )

    compacto_minusculas = compacto.lower()

    puntaje = 0

    # --------------------------------------------------------
    # ELEMENTOS MATEMÁTICOS
    # --------------------------------------------------------

    if "=" in texto:
        puntaje += 10

    if "dy/dx" in compacto_minusculas:
        puntaje += 12

    if "dx" in compacto_minusculas:
        puntaje += 5

    if "dy" in compacto_minusculas:
        puntaje += 5

    if "x" in compacto_minusculas:
        puntaje += 2

    if "y" in compacto_minusculas:
        puntaje += 2

    if "(" in texto and ")" in texto:
        puntaje += 3

    if any(
        operador in texto
        for operador in ("+", "-", "*", "/", "^")
    ):
        puntaje += 3

    # --------------------------------------------------------
    # PENALIZAR CARACTERES SOSPECHOSOS
    # --------------------------------------------------------

    caracteres_raros = (
        "%",
        "|",
        "_",
        "~",
    )

    for caracter in caracteres_raros:
        puntaje -= texto.count(caracter) * 2

    if len(texto) > 150:
        puntaje -= 8

    return puntaje


# ============================================================
# COMPATIBILIDAD CON FUNCIÓN ANTERIOR
# ============================================================

def _puntuar_resultado(texto):
    """
    Alias para mantener compatibilidad.
    """

    return evaluar_resultado_ocr(texto)


# ============================================================
# LEER ECUACIÓN DESDE UNA IMAGEN
# ============================================================

def leer_ecuacion(archivo):
    """
    Ejecuta el proceso completo de reconocimiento OCR.

    Flujo:
        1. Verificar Tesseract.
        2. Abrir la imagen.
        3. Preprocesar la imagen.
        4. Generar variantes.
        5. Ejecutar diferentes configuraciones OCR.
        6. Normalizar las transcripciones.
        7. Seleccionar el resultado con mejor puntuación.

    Retorna:
        imagen_original,
        imagen_procesada,
        texto_detectado

    El usuario debe verificar el texto reconocido
    antes de resolver la ecuación.
    """

    # --------------------------------------------------------
    # 1. VERIFICAR TESSERACT
    # --------------------------------------------------------

    ruta_tesseract = configurar_tesseract()

    if ruta_tesseract is None:
        raise RuntimeError(
            "Tesseract OCR no está instalado o VanessaEDO "
            "no pudo localizar su ejecutable. "
            "Instala Tesseract y comprueba su configuración."
        )

    # --------------------------------------------------------
    # 2. PREPARAR IMAGEN PRINCIPAL
    # --------------------------------------------------------

    imagen_original, imagen_procesada = preprocesar_imagen(
        archivo
    )

    # --------------------------------------------------------
    # 3. GENERAR VARIANTES
    # --------------------------------------------------------

    _, variantes = generar_variantes_ocr(
        archivo
    )

    # --------------------------------------------------------
    # 4. RECONOCIMIENTO OCR
    # --------------------------------------------------------

    resultados = []

    errores_ocr = []

    for variante in variantes:

        for configuracion in CONFIGURACIONES_TESSERACT:

            try:
                texto_bruto = pytesseract.image_to_string(
                    variante,
                    lang="eng",
                    config=configuracion,
                    timeout=20,
                )

            except Exception as error:
                errores_ocr.append(str(error))
                continue

            texto_normalizado = normalizar_texto_ocr(
                texto_bruto
            )

            if (
                texto_normalizado
                and texto_normalizado not in resultados
            ):
                resultados.append(
                    texto_normalizado
                )

    # --------------------------------------------------------
    # 5. COMPROBAR RESULTADOS
    # --------------------------------------------------------

    if not resultados:

        if errores_ocr:
            raise RuntimeError(
                "Tesseract no pudo completar el reconocimiento "
                "de la imagen. Comprueba que el motor OCR esté "
                "instalado correctamente y que disponga de los "
                "datos del idioma inglés."
            )

        texto_detectado = ""

    else:

        # Elegir la transcripción con mejor puntuación.
        texto_detectado = max(
            resultados,
            key=evaluar_resultado_ocr,
        )

    # --------------------------------------------------------
    # 6. DEVOLVER RESULTADOS
    # --------------------------------------------------------

    return (
        imagen_original,
        imagen_procesada,
        texto_detectado,
    )


# ============================================================
# INFORMACIÓN DEL MÓDULO
# ============================================================

def informacion_lector_ocr():
    """
    Devuelve información descriptiva del módulo OCR.
    Puede utilizarse en la documentación de VanessaEDO.
    """

    return {
        "nombre": "Lector de ecuaciones mediante OCR",

        "descripcion": (
            "Permite reconocer caracteres matemáticos "
            "presentes en imágenes mediante Tesseract OCR."
        ),

        "objetivo": (
            "Facilitar el ingreso de ecuaciones diferenciales "
            "a partir de fotografías o imágenes."
        ),

        "herramientas": (
            "OpenCV, NumPy, Pillow y Tesseract OCR."
        ),

        "procesamiento": (
            "Escala de grises, ampliación, mejora de contraste, "
            "reducción de ruido y binarización."
        ),

        "limitacion": (
            "El reconocimiento óptico de caracteres puede "
            "cometer errores al interpretar símbolos, exponentes "
            "y expresiones matemáticas. Por eso el resultado "
            "debe verificarse antes de resolver la ecuación."
        ),
    }
