"""
Motor matemático de ecuaciones no exactas y de su factor integrante.

    M(x,y) dx + N(x,y) dy = 0,   con  M_y ≠ N_x

Motor propio del módulo «Ecuaciones no exactas»: comprueba que
M_y ≠ N_x, busca μ(x) o μ(y) y construye la función potencial de la
ecuación transformada. No depende de los motores de otros métodos y no
usa Streamlit.
"""

import sympy as sp

from src.core.forma_diferencial import extraer_mn
from src.core.parser import x, y


# ============================================================
# FACTOR INTEGRANTE μ(x) O μ(y)
# ============================================================

def analizar_factor_integrante(M, N, variable_elegida):
    """
    Analiza M(x,y)dx + N(x,y)dy = 0 para un factor que dependa
    de una sola variable:

        μ(x) = exp( ∫ (M_y − N_x)/N dx )   si el cociente depende solo de x
        μ(y) = exp( ∫ (N_x − M_y)/M dy )   si el cociente depende solo de y

    Comprueba la dependencia del cociente y verifica simbólicamente
    que la ecuación multiplicada por μ sea exacta. Cuando el caso no
    se puede aplicar, 'razon' explica el motivo y 'verificacion'
    queda en None: nunca se inventa un factor.
    """

    if variable_elegida not in ("x", "y"):
        raise ValueError(
            "La variable del factor integrante debe ser 'x' o 'y'."
        )

    M = sp.sympify(M)
    N = sp.sympify(N)

    My = sp.simplify(sp.diff(M, y))
    Nx = sp.simplify(sp.diff(N, x))
    diferencia = sp.simplify(My - Nx)

    resultado = {
        "M": M,
        "N": N,
        "My": My,
        "Nx": Nx,
        "diferencia": diferencia,
        "exacta": diferencia == 0,
        "variable": variable_elegida,
        "factor": None,
        "cociente": None,
        "integral_factor": None,
        "razon": None,
        "muM": None,
        "muN": None,
        "muMy": None,
        "muNx": None,
        "verificacion": None,
    }

    # Una ecuación exacta no necesita factor integrante.
    if resultado["exacta"]:
        resultado["razon"] = (
            "La ecuación ya es exacta porque M_y = N_x. "
            "No necesita factor integrante."
        )
        return resultado

    # --------------------------------------------------------
    # CASO A: FACTOR INTEGRANTE QUE DEPENDE DE x
    # --------------------------------------------------------

    if variable_elegida == "x":

        if sp.simplify(N) == 0:
            resultado["razon"] = (
                "N es cero. No se puede aplicar la fórmula "
                "habitual de μ(x) porque habría una división entre cero."
            )
            return resultado

        cociente = sp.simplify((My - Nx) / N)
        resultado["cociente"] = cociente

        if cociente.has(y):
            resultado["razon"] = (
                "El cociente (M_y - N_x)/N contiene variables "
                "distintas de x. No se puede aplicar la fórmula "
                "de μ(x). Se comprobará el caso μ(y)."
            )
            return resultado

        integral_factor = sp.integrate(cociente, x)

    # --------------------------------------------------------
    # CASO B: FACTOR INTEGRANTE QUE DEPENDE DE y
    # --------------------------------------------------------

    else:

        if sp.simplify(M) == 0:
            resultado["razon"] = (
                "M es cero. No se puede aplicar la fórmula "
                "habitual de μ(y) porque habría una división entre cero."
            )
            return resultado

        cociente = sp.simplify((Nx - My) / M)
        resultado["cociente"] = cociente

        if cociente.has(x):
            resultado["razon"] = (
                "El cociente (N_x - M_y)/M contiene variables "
                "distintas de y. No se puede aplicar la fórmula "
                "de μ(y). Se comprobará el caso μ(x)."
            )
            return resultado

        integral_factor = sp.integrate(cociente, y)

    # La integral debe existir en forma cerrada y ser finita.
    if (
        integral_factor.has(sp.Integral)
        or integral_factor.has(sp.nan, sp.zoo, sp.oo, -sp.oo)
    ):
        resultado["razon"] = (
            "SymPy no pudo expresar la integral del cociente "
            "en una forma cerrada y válida."
        )
        return resultado

    mu = sp.simplify(sp.exp(integral_factor))

    if mu.has(sp.nan, sp.zoo, sp.oo, -sp.oo) or mu == 0:
        resultado["razon"] = (
            "No se obtuvo un factor integrante válido. "
            "Revisa el dominio de la ecuación."
        )
        return resultado

    # Multiplicar ambos coeficientes y verificar la exactitud.
    muM = sp.simplify(mu * M)
    muN = sp.simplify(mu * N)
    muMy = sp.simplify(sp.diff(muM, y))
    muNx = sp.simplify(sp.diff(muN, x))

    resultado.update({
        "factor": mu,
        "integral_factor": integral_factor,
        "muM": muM,
        "muN": muN,
        "muMy": muMy,
        "muNx": muNx,
    })

    if sp.simplify(muMy - muNx) != 0:
        resultado["razon"] = (
            "Se obtuvo un candidato a factor integrante, "
            "pero la comprobación simbólica no confirmó "
            "que la ecuación transformada sea exacta."
        )
        return resultado

    resultado["verificacion"] = True
    return resultado


# ============================================================
# FUNCIÓN POTENCIAL DE LA ECUACIÓN TRANSFORMADA
# ============================================================

def resolver_potencial_transformado(resultado):
    """
    Construye la función potencial de μM dx + μN dy = 0 con la
    función construir_potencial de este módulo. Devuelve None si el
    factor no fue verificado.
    """

    if resultado.get("verificacion") is not True:
        return None

    try:
        solucion = construir_potencial(resultado["muM"], resultado["muN"])
    except (ValueError, TypeError, NotImplementedError) as error:
        raise ValueError(
            "La ecuación transformada fue verificada como exacta, "
            "pero no fue posible construir su función potencial. "
            f"Detalle: {error}"
        ) from error

    if (
        not solucion
        or "potencial" not in solucion
        or "solucion_general" not in solucion
        or solucion.get("potencial_verificado") is not True
    ):
        raise ValueError(
            "No se obtuvo una función potencial verificada "
            "para la ecuación transformada."
        )

    return solucion


# ============================================================
# FUNCIÓN POTENCIAL (propia de este módulo)
# ============================================================

def construir_potencial(M, N):
    """
    Construye F(x,y) para M dx + N dy = 0 cuando ya es exacta:
    F = ∫M dx + g(y), con g'(y) = N − ∂(∫M dx)/∂y. Verifica F_x = M y
    F_y = N. Devuelve un diccionario con cada resultado intermedio.
    """
    M = sp.sympify(M)
    N = sp.sympify(N)
    integral_M = sp.simplify(sp.integrate(M, x))
    derivada_integral_M_y = sp.simplify(sp.diff(integral_M, y))
    g_prima = sp.simplify(N - derivada_integral_M_y)
    g_y = sp.simplify(sp.integrate(g_prima, y))
    potencial = sp.simplify(integral_M + g_y)
    verificacion_M = sp.simplify(sp.diff(potencial, x) - M)
    verificacion_N = sp.simplify(sp.diff(potencial, y) - N)
    return {
        "M": M, "N": N,
        "integral_M": integral_M,
        "derivada_integral_M_y": derivada_integral_M_y,
        "g_prima": g_prima, "g_y": g_y,
        "potencial": potencial,
        "verificacion_M": verificacion_M,
        "verificacion_N": verificacion_N,
        "potencial_verificado": verificacion_M == 0 and verificacion_N == 0,
        "solucion_general": sp.Eq(potencial, sp.Symbol("C")),
    }


# ============================================================
# ANÁLISIS COMPLETO DE UNA ECUACIÓN NO EXACTA
# ============================================================

def resolver_no_exacta(texto):
    """
    Analiza una ecuación diferencial de la forma:

        M(x,y) dx + N(x,y) dy = 0

    Comprueba si es exacta y, cuando es posible, busca un factor
    integrante que dependa solamente de x o solamente de y
    (primero μ(x), después μ(y)).
    """

    M, N = extraer_mn(texto)

    analisis_x = analizar_factor_integrante(M, N, "x")

    if analisis_x["exacta"]:
        raise ValueError(
            "La ecuación ingresada ya es exacta. "
            "Utiliza el módulo de Ecuaciones Exactas."
        )

    base = {
        "M": M,
        "N": N,
        "My": analisis_x["My"],
        "Nx": analisis_x["Nx"],
        "diferencia": analisis_x["diferencia"],
        "candidato_x": analisis_x["cociente"],
        "candidato_y": None,
        "variable_factor": None,
        "integrando_factor": None,
        "integral_factor": None,
        "tipo_factor": None,
        "factor_integrante": None,
    }

    if analisis_x["verificacion"] is True:
        return {
            **base,
            "variable_factor": x,
            "integrando_factor": analisis_x["cociente"],
            "integral_factor": sp.simplify(analisis_x["integral_factor"]),
            "tipo_factor": "μ(x)",
            "factor_integrante": analisis_x["factor"],
        }

    analisis_y = analizar_factor_integrante(M, N, "y")
    base["candidato_y"] = analisis_y["cociente"]

    if analisis_y["verificacion"] is True:
        return {
            **base,
            "variable_factor": y,
            "integrando_factor": analisis_y["cociente"],
            "integral_factor": sp.simplify(analisis_y["integral_factor"]),
            "tipo_factor": "μ(y)",
            "factor_integrante": analisis_y["factor"],
        }

    return base
