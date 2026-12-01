"""
Motor matemático de ecuaciones exactas:  M dx + N dy = 0 con M_y = N_x.
"""

import sympy as sp

from src.core.forma_diferencial import extraer_mn
from src.core.parser import x, y


def resolver_exacta(texto):
    """
    Resuelve una ecuación diferencial exacta de la forma:

        M(x,y)dx + N(x,y)dy = 0

    Procedimiento:

    1. Extraer M y N.
    2. Calcular My y Nx.
    3. Verificar exactitud.
    4. Integrar M respecto de x.
    5. Encontrar g'(y).
    6. Integrar g'(y).
    7. Construir F(x,y).
    8. Verificar la función potencial.
    9. Obtener F(x,y) = C.
    """

    # ==========================================================
    # 1. EXTRAER M Y N
    # ==========================================================

    M, N = extraer_mn(texto)

    # ==========================================================
    # 2. DERIVADAS PARCIALES
    # ==========================================================

    My = sp.simplify(
        sp.diff(M, y)
    )

    Nx = sp.simplify(
        sp.diff(N, x)
    )

    diferencia = sp.simplify(
        My - Nx
    )

    # ==========================================================
    # 3. VERIFICAR EXACTITUD
    # ==========================================================

    es_exacta = diferencia == 0

    if not es_exacta:
        raise ValueError(
            "La ecuación ingresada no es exacta porque "
            "∂M/∂y es diferente de ∂N/∂x. "
            "Utiliza el módulo de Ecuaciones No Exactas."
        )

    # ==========================================================
    # 4. INTEGRAR M RESPECTO DE x
    # ==========================================================

    integral_M = sp.simplify(
        sp.integrate(M, x)
    )

    # ==========================================================
    # 5. ENCONTRAR g'(y)
    # ==========================================================

    derivada_integral_M_y = sp.simplify(
        sp.diff(integral_M, y)
    )

    g_prima = sp.simplify(
        N - derivada_integral_M_y
    )

    # ==========================================================
    # 6. ENCONTRAR g(y)
    # ==========================================================

    g_y = sp.simplify(
        sp.integrate(g_prima, y)
    )

    # ==========================================================
    # 7. CONSTRUIR FUNCIÓN POTENCIAL
    # ==========================================================

    potencial = sp.simplify(
        integral_M + g_y
    )

    # ==========================================================
    # 8. VERIFICAR FUNCIÓN POTENCIAL
    # ==========================================================

    verificacion_M = sp.simplify(
        sp.diff(potencial, x) - M
    )

    verificacion_N = sp.simplify(
        sp.diff(potencial, y) - N
    )

    potencial_verificado = (
        verificacion_M == 0
        and verificacion_N == 0
    )

    if not potencial_verificado:
        raise ValueError(
            "Se obtuvo una función potencial, pero no superó "
            "la verificación simbólica."
        )

    # ==========================================================
    # 9. SOLUCIÓN GENERAL
    # ==========================================================

    C = sp.Symbol("C")

    solucion_general = sp.Eq(
        potencial,
        C,
    )

    # ==========================================================
    # 10. DEVOLVER RESULTADOS
    # ==========================================================

    return {
        "M": M,
        "N": N,

        "My": My,
        "Nx": Nx,

        "diferencia": diferencia,
        "es_exacta": es_exacta,

        "integral_M": integral_M,
        "derivada_integral_M_y": derivada_integral_M_y,

        "g_prima": g_prima,
        "g_y": g_y,

        "potencial": potencial,

        "verificacion_M": verificacion_M,
        "verificacion_N": verificacion_N,
        "potencial_verificado": potencial_verificado,

        "solucion_general": solucion_general,
    }