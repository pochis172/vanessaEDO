
"""
EVALUADOR NUMÉRICO CON NUMPY Y SYMPY
Proyecto: VanessaEDO

Este módulo permite:
- Extraer expresiones matemáticas de soluciones simbólicas.
- Identificar constantes de integración sin determinar.
- Generar intervalos numéricos mediante NumPy.
- Convertir expresiones de SymPy en funciones numéricas.
- Evaluar soluciones diferenciales.
- Crear tablas de valores para su visualización en Streamlit.

"""

import numpy as np
import sympy as sp

from src.core.parser import x


# ============================================================
# CONSTANTES DE CONFIGURACIÓN
# ============================================================

MINIMO_PUNTOS = 2
MAXIMO_PUNTOS = 10000


# ============================================================
# VALIDACIÓN DE VALORES NUMÉRICOS
# ============================================================

def _validar_numero(valor, nombre):
    """
    Convierte un valor a número decimal y comprueba
    que sea finito.
    """

    try:
        numero = float(valor)

    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(
            f"El valor de {nombre} debe ser numérico."
        ) from error

    if not np.isfinite(numero):
        raise ValueError(
            f"El valor de {nombre} debe ser un número finito."
        )

    return numero


def _validar_cantidad(cantidad):
    """
    Comprueba que la cantidad de puntos sea un entero válido.
    """

    if isinstance(cantidad, (bool, np.bool_)):
        raise ValueError(
            "La cantidad de puntos debe ser un número entero."
        )

    try:
        cantidad_numerica = float(cantidad)
        cantidad_entera = int(cantidad_numerica)

    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(
            "La cantidad de puntos debe ser un número entero."
        ) from error

    if (
        not np.isfinite(cantidad_numerica)
        or cantidad_numerica != cantidad_entera
    ):
        raise ValueError(
            "La cantidad de puntos debe ser un número entero."
        )

    if cantidad_entera < MINIMO_PUNTOS:
        raise ValueError(
            f"La cantidad de puntos debe ser como mínimo "
            f"{MINIMO_PUNTOS}."
        )

    if cantidad_entera > MAXIMO_PUNTOS:
        raise ValueError(
            f"La cantidad de puntos no puede superar "
            f"{MAXIMO_PUNTOS}."
        )

    return cantidad_entera


# ============================================================
# EXTRAER LA EXPRESIÓN DE UNA SOLUCIÓN
# ============================================================

def extraer_expresion_solucion(solucion):
    """
    Recibe una solución de SymPy, por ejemplo:

        Eq(y(x), 2*exp(3*x))

    y devuelve únicamente:

        2*exp(3*x)

    También acepta directamente una expresión simbólica.

    Comprueba que no existan constantes de integración
    ni símbolos diferentes de la variable independiente x.
    """

    if solucion is None:
        raise ValueError(
            "No existe una solución para evaluar."
        )

    # --------------------------------------------------------
    # EXTRAER EL LADO DERECHO DE UNA ECUACIÓN
    # --------------------------------------------------------

    if isinstance(solucion, sp.Equality):
        expresion = solucion.rhs

    elif isinstance(solucion, sp.Basic):
        expresion = solucion

    else:
        raise ValueError(
            "La solución debe ser una expresión o ecuación de SymPy."
        )

    if expresion.has(sp.Integral):
        raise ValueError(
            "La solución contiene integrales sin resolver. "
            "No es posible realizar la evaluación numérica."
        )

    if expresion.has(sp.Derivative):
        raise ValueError(
            "La solución contiene derivadas sin evaluar. "
            "Simplifica o resuelve la expresión antes de continuar."
        )

    expresion = sp.simplify(expresion)

    # --------------------------------------------------------
    # COMPROBAR CONSTANTES Y SÍMBOLOS ADICIONALES
    # --------------------------------------------------------

    simbolos_adicionales = [
        simbolo
        for simbolo in expresion.free_symbols
        if simbolo != x
    ]

    if simbolos_adicionales:

        nombres = ", ".join(
            sorted(str(simbolo) for simbolo in simbolos_adicionales)
        )

        raise ValueError(
            "La solución todavía contiene constantes "
            "o símbolos sin determinar: "
            f"{nombres}. "
            "Utiliza una condición inicial antes "
            "de realizar la prueba numérica."
        )

    # --------------------------------------------------------
    # COMPROBAR QUE LA EXPRESIÓN SEA VÁLIDA
    # --------------------------------------------------------

    if expresion.has(sp.nan, sp.zoo, sp.oo, -sp.oo):

        raise ValueError(
            "La solución contiene valores matemáticos indefinidos "
            "o infinitos."
        )

    return expresion


# ============================================================
# GENERAR VALORES DE X
# ============================================================

def generar_valores_x(
    inicio,
    fin,
    cantidad,
):
    """
    Genera valores igualmente espaciados utilizando NumPy.

    Parámetros:
        inicio: límite inferior del intervalo.
        fin: límite superior del intervalo.
        cantidad: número de puntos que se generarán.

    Retorna:
        Arreglo NumPy con los valores de x.
    """

    inicio = _validar_numero(
        inicio,
        "el límite inicial",
    )

    fin = _validar_numero(
        fin,
        "el límite final",
    )

    cantidad = _validar_cantidad(cantidad)

    if inicio >= fin:
        raise ValueError(
            "El valor inicial de x debe ser menor "
            "que el valor final."
        )

    try:
        valores_x = np.linspace(
            inicio,
            fin,
            cantidad,
            dtype=float,
        )

    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(
            "No fue posible generar el intervalo numérico."
        ) from error

    if not np.all(np.isfinite(valores_x)):
        raise ValueError(
            "El intervalo generado contiene valores no válidos."
        )

    return valores_x


# ============================================================
# EVALUAR SOLUCIÓN NUMÉRICAMENTE
# ============================================================

def evaluar_solucion(
    solucion,
    inicio=0,
    fin=2,
    cantidad=20,
):
    """
    Evalúa numéricamente una solución simbólica de SymPy.

    Ejemplo:

        y = 2*exp(3*x)

    para un intervalo:

        x = 0, 0.5, 1, ...

    Parámetros:
        solucion: expresión o ecuación de SymPy.
        inicio: límite inferior del intervalo.
        fin: límite superior del intervalo.
        cantidad: cantidad de puntos.

    Retorna:
        Una tupla con:
            valores_x
            valores_y
    """

    # --------------------------------------------------------
    # 1. EXTRAER EXPRESIÓN
    # --------------------------------------------------------

    expresion = extraer_expresion_solucion(
        solucion
    )

    # --------------------------------------------------------
    # 2. GENERAR INTERVALO
    # --------------------------------------------------------

    valores_x = generar_valores_x(
        inicio,
        fin,
        cantidad,
    )

    # --------------------------------------------------------
    # 3. CONVERTIR SYMPY A NUMPY
    # --------------------------------------------------------

    try:
        funcion_numpy = sp.lambdify(
            x,
            expresion,
            modules=["numpy"],
        )

    except Exception as error:
        raise ValueError(
            "No fue posible convertir la expresión "
            "simbólica en una función numérica."
        ) from error

    # --------------------------------------------------------
    # 4. EVALUAR FUNCIÓN
    # --------------------------------------------------------

    try:
        valores_y = funcion_numpy(
            valores_x
        )

    except Exception as error:
        raise ValueError(
            "No fue posible evaluar numéricamente "
            "la solución en el intervalo seleccionado. "
            "Comprueba que la expresión esté definida."
        ) from error

    # --------------------------------------------------------
    # 5. CONVERTIR RESULTADO A ARREGLO NUMPY
    # --------------------------------------------------------

    try:
        valores_y = np.asarray(valores_y)

    except (TypeError, ValueError) as error:
        raise ValueError(
            "El resultado de la evaluación no tiene "
            "un formato numérico válido."
        ) from error

    # --------------------------------------------------------
    # 6. COMPROBAR RESULTADOS COMPLEJOS
    # --------------------------------------------------------

    if np.iscomplexobj(valores_y):

        if np.any(
            np.abs(np.imag(valores_y)) > 1e-12
        ):
            raise ValueError(
                "La solución produce valores complejos "
                "en parte del intervalo seleccionado. "
                "Verifica el dominio de la función."
            )

        valores_y = np.real(valores_y)

    # --------------------------------------------------------
    # 7. CONVERTIR A NÚMEROS DECIMALES
    # --------------------------------------------------------

    try:
        valores_y = np.asarray(
            valores_y,
            dtype=float,
        )

    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(
            "La solución produjo resultados que no "
            "pueden convertirse a números reales."
        ) from error

    # --------------------------------------------------------
    # 8. TRATAR FUNCIONES CONSTANTES
    # --------------------------------------------------------

    if valores_y.ndim == 0:

        valores_y = np.full(
            valores_x.shape,
            float(valores_y),
            dtype=float,
        )

    else:

        try:
            valores_y = np.broadcast_to(
                valores_y,
                valores_x.shape,
            ).astype(float, copy=True)

        except ValueError as error:
            raise ValueError(
                "La función produjo una cantidad de resultados "
                "incompatible con los puntos del intervalo."
            ) from error

    # --------------------------------------------------------
    # 9. COMPROBAR RESULTADOS INVÁLIDOS
    # --------------------------------------------------------

    if not np.all(np.isfinite(valores_y)):

        raise ValueError(
            "La solución produjo valores no válidos "
            "en parte del intervalo seleccionado. "
            "Comprueba si existen divisiones por cero, "
            "raíces negativas o discontinuidades."
        )

    return (
        valores_x,
        valores_y,
    )


# ============================================================
# CREAR TABLA NUMÉRICA
# ============================================================

def crear_tabla_numerica(
    solucion,
    inicio=0,
    fin=2,
    cantidad=20,
):
    """
    Crea una tabla de valores numéricos para mostrar
    posteriormente en Streamlit.

    Cada fila contiene:

        x
        y(x)

    Retorna:
        Lista de diccionarios.
    """

    valores_x, valores_y = evaluar_solucion(
        solucion,
        inicio,
        fin,
        cantidad,
    )

    tabla = []

    for valor_x, valor_y in zip(
        valores_x,
        valores_y,
    ):

        tabla.append({
            "x": float(valor_x),
            "y(x)": float(valor_y),
        })

    return tabla


# ============================================================
# INFORMACIÓN DEL EVALUADOR NUMÉRICO
# ============================================================

def informacion_evaluador():
    """
    Proporciona información descriptiva del módulo.

    Puede utilizarse para documentar su funcionamiento
    dentro de la interfaz educativa de VanessaEDO.
    """

    return {
        "nombre": "Evaluador numérico con NumPy",

        "descripcion": (
            "Este módulo permite evaluar numéricamente "
            "soluciones simbólicas de ecuaciones diferenciales "
            "utilizando las bibliotecas SymPy y NumPy."
        ),

        "objetivo": (
            "Obtener valores aproximados de una solución "
            "matemática en diferentes puntos de un intervalo."
        ),

        "herramientas": (
            "SymPy para manipulación simbólica y NumPy "
            "para cálculos numéricos."
        ),

        "funciones": [
            "extraer_expresion_solucion",
            "generar_valores_x",
            "evaluar_solucion",
            "crear_tabla_numerica",
        ],

        "resultados": (
            "Arreglos numéricos y tablas de valores "
            "que pueden utilizarse para representar "
            "gráficamente las soluciones."
        ),
    }
