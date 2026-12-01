"""
Lectura de ecuaciones en forma diferencial  M(x,y)dx + N(x,y)dy = 0.

Solo interpreta el texto y devuelve M y N; no resuelve. La usan los
módulos que trabajan con dx y dy (exactas, no exactas y factor
integrante para no exactas), cada uno con su propio motor.
"""

import re

import sympy as sp

from src.core.parser import parsear_expresion



def _limpiar_expresion(texto):
    """
    Limpia una expresión antes de enviarla al parser,
    conservando los paréntesis que forman parte de ella.
    """

    texto = str(texto).strip()

    # Eliminar un único asterisco final si representa
    # el operador de multiplicación antes del diferencial.
    if texto.endswith("*") and not texto.endswith("**"):
        texto = texto[:-1].strip()

    # Quitar paréntesis exteriores únicamente cuando
    # realmente encierran toda la expresión.
    if texto.startswith("(") and texto.endswith(")"):
        nivel = 0
        encierra_todo = True

        for i, caracter in enumerate(texto):
            if caracter == "(":
                nivel += 1
            elif caracter == ")":
                nivel -= 1

            if nivel == 0 and i < len(texto) - 1:
                encierra_todo = False
                break

        if encierra_todo and nivel == 0:
            texto = texto[1:-1].strip()

    return texto

_DIFERENCIAL_X = sp.Symbol("DIFX")
_DIFERENCIAL_Y = sp.Symbol("DIFY")


def _extraer_mn_simbolico(texto):
    """
    Extrae M y N sin depender del orden de los diferenciales.

    Sustituye dx y dy por símbolos auxiliares, interpreta el
    lado izquierdo como una expresión lineal en ellos y obtiene:

        M = coeficiente de dx,   N = coeficiente de dy.

    Permite entradas como  x dy + y dx = 0.
    """
    from src.core.parser import DICCIONARIO_LOCAL

    texto = str(texto).replace(" ", "")

    if "=" in texto:
        izquierda, derecha = texto.split("=", 1)

        if derecha not in ("0", "+0", "-0"):
            raise ValueError(
                "Para este módulo utiliza la forma "
                "M(x,y)dx + N(x,y)dy = 0."
            )

        texto = izquierda

    def _reemplazar(coincidencia):
        anterior = texto[coincidencia.start() - 1] if coincidencia.start() else ""
        simbolo = "DIFX" if coincidencia.group() == "dx" else "DIFY"

        if anterior and (anterior.isalnum() or anterior == ")"):
            return "*" + simbolo

        return simbolo

    texto_simbolico = re.sub(r"d[xy]", _reemplazar, texto)

    locales = dict(DICCIONARIO_LOCAL)
    locales["DIFX"] = _DIFERENCIAL_X
    locales["DIFY"] = _DIFERENCIAL_Y

    expresion = sp.expand(
        parsear_expresion(texto_simbolico, locales)
    )

    M = sp.simplify(sp.diff(expresion, _DIFERENCIAL_X))
    N = sp.simplify(sp.diff(expresion, _DIFERENCIAL_Y))

    residuo = sp.simplify(
        expresion - M * _DIFERENCIAL_X - N * _DIFERENCIAL_Y
    )

    if (
        residuo != 0
        or M.has(_DIFERENCIAL_X, _DIFERENCIAL_Y)
        or N.has(_DIFERENCIAL_X, _DIFERENCIAL_Y)
        or M == 0
        or N == 0
    ):
        raise ValueError(
            "La ecuación debe tener la forma "
            "M(x,y)dx + N(x,y)dy = 0."
        )

    return M, N


def extraer_mn(texto):
    """
    Extrae M y N. Si dy aparece antes que dx, o si la lectura
    directa falla, utiliza la extracción simbólica.
    """
    texto_sin_espacios = "" if texto is None else str(texto).replace(" ", "")
    posicion_dx = texto_sin_espacios.find("dx")
    posicion_dy = texto_sin_espacios.find("dy")

    if 0 <= posicion_dy < posicion_dx:
        try:
            return _extraer_mn_simbolico(texto_sin_espacios)
        except Exception:
            pass

    try:
        return _extraer_mn_directo(texto)
    except ValueError as error_directo:
        if posicion_dx == -1 or posicion_dy == -1:
            raise

        try:
            return _extraer_mn_simbolico(texto_sin_espacios)
        except Exception:
            raise error_directo


def _extraer_mn_directo(texto):
    """
    Extrae M(x,y) y N(x,y) de una ecuación de la forma:

        M(x,y)dx + N(x,y)dy = 0

    Ejemplo:

        2*x*y dx + x**2 dy = 0

    produce:

        M = 2*x*y
        N = x**2
    """

    if texto is None:
        raise ValueError("La ecuación está vacía.")

    texto = str(texto).strip()

    if not texto:
        raise ValueError("La ecuación está vacía.")

    # ==========================================================
    # NORMALIZACIÓN
    # ==========================================================

    texto = texto.replace("−", "-")
    texto = texto.replace("–", "-")
    texto = texto.replace("·", "*")
    texto = texto.replace("×", "*")
    texto = texto.replace(" ", "")

    # ==========================================================
    # VERIFICAR = 0
    # ==========================================================

    if "=" in texto:
        izquierda, derecha = texto.split("=", 1)

        derecha = derecha.strip()

        if derecha not in ("0", "+0", "-0"):
            raise ValueError(
                "Para este módulo utiliza la forma "
                "M(x,y)dx + N(x,y)dy = 0."
            )

        texto = izquierda

    # ==========================================================
    # VERIFICAR DIFERENCIALES
    # ==========================================================

    if "dx" not in texto or "dy" not in texto:
        raise ValueError(
            "La ecuación debe contener los diferenciales dx y dy."
        )

    # ==========================================================
    # EXTRAER M(x,y)
    # ==========================================================

    posicion_dx = texto.find("dx")

    if posicion_dx == -1:
        raise ValueError(
            "No se encontró el diferencial dx."
        )

    texto_M = texto[:posicion_dx]

    resto = texto[posicion_dx + 2:]

    # ==========================================================
    # EXTRAER N(x,y)
    # ==========================================================

    posicion_dy = resto.find("dy")

    if posicion_dy == -1:
        raise ValueError(
            "No se encontró el diferencial dy."
        )

    texto_N = resto[:posicion_dy]

    sobrante = resto[posicion_dy + 2:]

    if sobrante:
        raise ValueError(
            "Se encontró contenido después del diferencial dy."
        )

    # ==========================================================
    # LIMPIAR M Y N
    # ==========================================================

    texto_M = _limpiar_expresion(texto_M)
    texto_N = _limpiar_expresion(texto_N)

    if not texto_M or texto_M == "+":
        texto_M = "1"

    elif texto_M == "-":
        texto_M = "-1"

    if not texto_N or texto_N == "+":
        texto_N = "1"

    elif texto_N == "-":
        texto_N = "-1"

    # ==========================================================
    # CONVERTIR A EXPRESIONES DE SYMPY
    # ==========================================================

    try:
        M = sp.simplify(
            parsear_expresion(texto_M)
        )

        N = sp.simplify(
            parsear_expresion(texto_N)
        )

    except Exception as error:
        raise ValueError(
            "No fue posible interpretar M(x,y) o N(x,y). "
            f"Detalle: {error}"
        ) from error

    return M, N
