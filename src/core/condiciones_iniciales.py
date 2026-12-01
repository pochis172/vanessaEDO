
import sympy as sp

from src.core.parser import x, y


# ============================================================
# 1. VALIDACIÓN DE VALORES REALES Y FINITOS
# ============================================================

def _es_real_finito(valor):
    """
    Comprueba si una expresión tiene un resultado real y finito.

    Detecta:
    - NaN (valor indefinido).
    - zoo (complejo infinito).
    - oo y -oo (infinito).
    - Resultados no reales.
    - Resultados no finitos.
    """

    valor = sp.simplify(valor)

    if valor.has(sp.nan, sp.zoo, sp.oo, -sp.oo):
        return False

    if valor.is_finite is False:
        return False

    if valor.is_real is False:
        return False

    return True


# ============================================================
# 2. VALIDAR EL DOMINIO EN UN PUNTO
# ============================================================

def validar_dominio_en_punto(
    expresiones,
    valores,
    etiqueta="punto inicial",
):
    """
    Evalúa expresiones matemáticas en un punto determinado.

    Comprueba que los resultados sean reales y finitos.

    Parámetros:
        expresiones: expresiones que se deben evaluar.
        valores: diccionario con las sustituciones.
        etiqueta: descripción del punto que se está validando.

    Retorna:
        Diccionario con las sustituciones realizadas.

    Lanza:
        ValueError si alguna expresión está fuera del dominio real
        o produce un resultado no finito.
    """

    try:
        sustituciones = {
            variable: sp.nsimplify(sp.sympify(valor))
            for variable, valor in valores.items()
        }

    except (TypeError, ValueError, sp.SympifyError) as error:
        raise ValueError(
            "Los valores de la condición inicial no son válidos. "
            "Introduce números reales para x₀ e y₀."
        ) from error

    coordenadas = ", ".join(
        f"{variable}={sp.sstr(coordenada)}"
        for variable, coordenada in sustituciones.items()
    )

    for expresion in expresiones:

        try:
            expresion_simbolica = sp.sympify(expresion)

            valor = sp.simplify(
                expresion_simbolica.subs(sustituciones)
            )

        except (TypeError, ValueError, sp.SympifyError, ZeroDivisionError) as error:
            raise ValueError(
                f"No fue posible evaluar una expresión en el {etiqueta} "
                f"({coordenadas}). Comprueba que el punto inicial "
                "pertenezca al dominio de la ecuación."
            ) from error

        if not _es_real_finito(valor):
            raise ValueError(
                f"El {etiqueta} ({coordenadas}) está fuera del dominio real "
                "de la ecuación o de la solución. Elige un punto inicial "
                "real y finito que no sea una singularidad."
            )

    return sustituciones


# ============================================================
# 3. CALCULAR LA CONSTANTE DE LA CONDICIÓN INICIAL
# ============================================================

def calcular_constante_inicial(
    potencial,
    x0,
    y0,
    restricciones=(),
    factores_no_cero=(),
):
    """
    Calcula la constante de integración aplicando una condición inicial.

    Para una solución implícita:

        F(x,y) = C

    y una condición inicial:

        x = x0, y = y0

    se calcula:

        C = F(x0,y0)

    Antes de calcular la constante, verifica que:

    1. Las restricciones pertenezcan al dominio real.
    2. El potencial tenga un valor real y finito.
    3. Los factores que deben ser distintos de cero no se anulen.
    4. El resultado de la constante sea real y finito.

    Parámetros:
        potencial:
            Función potencial F(x,y).

        x0:
            Valor inicial de x.

        y0:
            Valor inicial de y.

        restricciones:
            Expresiones adicionales que deben estar definidas
            en el punto inicial.

        factores_no_cero:
            Factores que deben ser diferentes de cero en el
            punto inicial, por ejemplo, el factor integrante.

    Retorna:
        La constante de integración C.

    Lanza:
        ValueError cuando la condición inicial no pertenece
        al dominio válido de la solución.
    """

    # --------------------------------------------------------
    # PASO 1. VALIDAR EL PUNTO INICIAL Y LAS RESTRICCIONES
    # --------------------------------------------------------

    sustituciones = validar_dominio_en_punto(
        (*restricciones, potencial),
        {
            x: x0,
            y: y0,
        },
        etiqueta="punto inicial",
    )

    # --------------------------------------------------------
    # PASO 2. VALIDAR LOS FACTORES QUE NO PUEDEN ANULARSE
    # --------------------------------------------------------

    for factor in factores_no_cero:

        try:
            valor_factor = sp.simplify(
                sp.sympify(factor).subs(sustituciones)
            )

        except (TypeError, ValueError, sp.SympifyError, ZeroDivisionError) as error:
            raise ValueError(
                "No fue posible evaluar el factor integrante "
                "en el punto inicial."
            ) from error

        if not _es_real_finito(valor_factor):
            raise ValueError(
                "El factor integrante no tiene un valor real y finito "
                "en el punto inicial. Elige otro punto dentro del dominio."
            )

        if valor_factor.is_zero is True:
            raise ValueError(
                "El factor integrante se anula en el punto inicial. "
                "Elige un punto donde el factor sea real, finito "
                "y distinto de cero."
            )

    # --------------------------------------------------------
    # PASO 3. CALCULAR LA CONSTANTE DE INTEGRACIÓN
    # --------------------------------------------------------

    constante = sp.simplify(
        sp.sympify(potencial).subs(sustituciones)
    )

    # --------------------------------------------------------
    # PASO 4. VERIFICAR EL RESULTADO
    # --------------------------------------------------------

    if not _es_real_finito(constante):
        raise ValueError(
            "La condición inicial no produce una constante "
            "de integración real y finita. Verifica los valores "
            "de x₀ e y₀."
        )

    return constante
