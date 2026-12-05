"""
Motor matemático del módulo «Factor integrante».

    y' + P(x) y = Q(x)   →   μ(x) = e^(∫P(x)dx)

Calcula μ(x), multiplica la ecuación, integra μ(x)Q(x) y obtiene la
solución. Es independiente del motor de ecuaciones lineales.
"""


import sympy as sp

from src.core.condiciones_iniciales import validar_dominio_en_punto
from src.core.supuestos import (
    constantes_no_nulas,
    residuo_es_cero_numericamente,
)
from src.core.parser import (
    normalizar_texto,
    parsear_expresion,
    x,
    y,
)


# ============================================================
# 1. IDENTIFICAR RAMAS ALGEBRAICAS DE ECUACIONES NO LINEALES
# ============================================================

def _ramas_algebraicas_verificadas(expresion, derivada):
    """
    Busca soluciones algebraicas especiales que se perderían
    al dividir por un factor que contiene y.
    """
    ramas = []

    for factor in sp.Mul.make_args(sp.factor(expresion)):
        if factor.has(derivada) or y not in factor.free_symbols:
            continue

        try:
            candidatas = sp.solve(factor, y)
        except (NotImplementedError, TypeError, ValueError):
            continue

        for candidata in candidatas:
            if candidata.has(y):
                continue

            residuo = sp.simplify(
                expresion.subs(
                    {
                        y: candidata,
                        derivada: sp.diff(candidata, x),
                    },
                    simultaneous=True,
                )
            )

            if residuo == 0:
                rama = sp.Eq(sp.Function("y")(x), candidata)

                if rama not in ramas:
                    ramas.append(rama)

    return ramas


# ============================================================
# 2. CONSTRUIR MENSAJES DE ERROR PARA ECUACIONES NO LINEALES
# ============================================================

def _error_no_lineal(expresion, derivada, motivo):
    ramas = _ramas_algebraicas_verificadas(
        expresion,
        derivada,
    )

    detalle_ramas = ""

    if ramas:
        detalle_ramas = (
            " Al factorizar la ecuación original, SymPy verificó "
            "la rama "
            + ", ".join(
                f"{sp.sstr(rama.lhs)} = {sp.sstr(rama.rhs)}"
                for rama in ramas
            )
            + ". No se divide por el factor que la genera."
        )

    return ValueError(
        "La ecuación no tiene la forma lineal y' + P(x)y = Q(x): "
        + motivo
        + detalle_ramas
    )


# ============================================================
# 3. IDENTIFICAR RAÍCES REALES DE UNA EXPRESIÓN
# ============================================================

def _raices_reales(expresion):
    expresion = sp.simplify(expresion)

    if expresion in (1, -1):
        return []

    try:
        candidatas = sp.solve(expresion, x)

    except (
        NotImplementedError,
        sp.PolynomialError,
        TypeError,
        ValueError,
    ):
        return []

    if not isinstance(candidatas, (list, tuple, set)):
        return []

    raices = []

    for candidata in candidatas:
        if candidata.free_symbols:
            continue

        if candidata.is_real is False:
            continue

        if candidata.is_real is True and candidata.is_finite is True:
            if candidata not in raices:
                raices.append(candidata)

    return raices


# ============================================================
# 4. RESOLVER ECUACIONES DIFERENCIALES LINEALES
# ============================================================

def resolver_lineal(texto, usar_condicion=False, x0=0, y0=1):
    """
    Resuelve ecuaciones diferenciales lineales de primer orden:

        y' + P(x)y = Q(x)

    También admite condiciones iniciales:

        y(x0) = y0

    Devuelve la solución general, particular, factor integrante,
    restricciones del dominio y verificación de la ecuación.
    """

    # --------------------------------------------------------
    # VALIDACIÓN DEL TEXTO
    # --------------------------------------------------------

    texto = normalizar_texto(texto)

    if not texto:
        raise ValueError(
            "Debes ingresar una ecuación diferencial."
        )

    texto = texto.replace("y'", "DER").replace("dy/dx", "DER")

    if "=" not in texto:
        raise ValueError(
            "La ecuación debe contener el signo '='."
        )

    izquierda, derecha = texto.split("=", 1)

    if not izquierda.strip() or not derecha.strip():
        raise ValueError(
            "La ecuación debe tener expresiones a ambos lados del signo '='."
        )

    # --------------------------------------------------------
    # REPRESENTAR LA DERIVADA COMO SÍMBOLO
    # --------------------------------------------------------

    derivada = sp.Symbol("DER")

    expresion_original = sp.expand(
        parsear_expresion(
            izquierda,
            {"DER": derivada},
        )
        -
        parsear_expresion(
            derecha,
            {"DER": derivada},
        )
    )

    # Constantes con letra (k, a, b...): se suponen reales y distintas
    # de cero; así SymPy no separa el caso k = 0 en una solución por
    # casos con la que no se puede despejar C.
    expresion_original, supuestos = constantes_no_nulas(
        expresion_original,
        excluir=(derivada,),
    )

    # --------------------------------------------------------
    # IDENTIFICAR EL COEFICIENTE DE LA DERIVADA
    # --------------------------------------------------------

    coef_derivada = sp.simplify(
        sp.diff(expresion_original, derivada)
    )

    if coef_derivada == 0:
        raise ValueError(
            "No se encontró la derivada dy/dx."
        )

    resto = sp.expand(
        expresion_original.subs(derivada, 0)
    )

    # Comprobar que la derivada aparezca de forma lineal.
    if sp.simplify(
        expresion_original
        - (coef_derivada * derivada + resto)
    ) != 0:

        raise _error_no_lineal(
            expresion_original,
            derivada,
            "la derivada aparece de forma no lineal.",
        )

    # El coeficiente de y' no puede depender de y.
    if y in coef_derivada.free_symbols:
        raise _error_no_lineal(
            expresion_original,
            derivada,
            "el coeficiente de y' depende de y.",
        )

    # El coeficiente debe depender solamente de x.
    if coef_derivada.has(y):
        raise _error_no_lineal(
            expresion_original,
            derivada,
            "el coeficiente de y' contiene variables distintas de x.",
        )

    # --------------------------------------------------------
    # IDENTIFICAR EL COEFICIENTE DE y Y EL TÉRMINO INDEPENDIENTE
    # --------------------------------------------------------

    coef_y = sp.simplify(
        sp.diff(resto, y)
    )

    termino_independiente = sp.simplify(
        resto - coef_y * y
    )

    if (
        y in coef_y.free_symbols
        or y in termino_independiente.free_symbols
        or sp.simplify(
            resto - (coef_y * y + termino_independiente)
        ) != 0
    ):

        raise _error_no_lineal(
            expresion_original,
            derivada,
            "y no aparece de forma lineal.",
        )

    # --------------------------------------------------------
    # IDENTIFICAR SINGULARIDADES DEL COEFICIENTE DE y'
    # --------------------------------------------------------

    singularidades_coeficiente = _raices_reales(
        coef_derivada
    )

    denominador_coeficiente = sp.denom(
        sp.together(coef_derivada)
    )

    if denominador_coeficiente not in (1, -1):

        singularidades_coeficiente.extend(
            raiz
            for raiz in _raices_reales(denominador_coeficiente)
            if raiz not in singularidades_coeficiente
        )

    # --------------------------------------------------------
    # VALIDAR LA CONDICIÓN INICIAL EN EL DOMINIO
    # --------------------------------------------------------

    x0_simbolico = sp.nsimplify(x0)

    if usar_condicion:

        valores_coeficiente = validar_dominio_en_punto(
            (coef_derivada,),
            {x: x0_simbolico},
            "punto inicial",
        )

        if sp.simplify(
            coef_derivada.subs(valores_coeficiente)
        ) == 0:

            raise ValueError(
                f"El coeficiente de y' se anula en "
                f"x₀={sp.sstr(x0_simbolico)}. "
                "La ecuación no puede normalizarse en ese punto; "
                "elige un punto inicial válido del dominio."
            )

    # --------------------------------------------------------
    # NORMALIZAR LA ECUACIÓN:
    #
    # y' + P(x)y = Q(x)
    # --------------------------------------------------------

    P = sp.simplify(
        coef_y / coef_derivada
    )

    Q = sp.simplify(
        -termino_independiente / coef_derivada
    )

    if P.has(y) or Q.has(y):
        raise _error_no_lineal(
            expresion_original,
            derivada,
            "los coeficientes normalizados dependen de y.",
        )

    # --------------------------------------------------------
    # IDENTIFICAR RESTRICCIONES DEL DOMINIO
    # --------------------------------------------------------

    restricciones_dominio = []

    for expresion in (coef_derivada, P, Q):

        denominador = sp.denom(
            sp.together(expresion)
        )

        if denominador not in (1, -1):
            if denominador not in restricciones_dominio:
                restricciones_dominio.append(denominador)

    singularidades = list(
        singularidades_coeficiente
    )

    for denominador in restricciones_dominio:

        for raiz in _raices_reales(denominador):

            if raiz not in singularidades:
                singularidades.append(raiz)

    singularidades.sort(
        key=sp.default_sort_key
    )

    # Validar P(x) y Q(x) en el punto inicial.
    if usar_condicion:

        validar_dominio_en_punto(
            (P, Q),
            {x: x0_simbolico},
            "punto inicial",
        )

    # --------------------------------------------------------
    # CALCULAR EL FACTOR INTEGRANTE
    #
    # μ(x) = exp( integral de P(x) dx )
    # --------------------------------------------------------

    integral_P = sp.integrate(P, x)

    if not isinstance(integral_P, sp.Basic):
        raise ValueError(
            "No fue posible calcular la integral necesaria "
            "para obtener el factor integrante."
        )

    mu = sp.simplify(
        sp.exp(integral_P)
    )

    if mu == 0:
        raise ValueError(
            "El factor integrante obtenido no es válido."
        )

    # --------------------------------------------------------
    # CALCULAR LA SOLUCIÓN GENERAL
    #
    # y = (integral de μ(x)Q(x) dx + C) / μ(x)
    # --------------------------------------------------------

    integral = sp.integrate(
        mu * Q,
        x,
    )

    constante_simbolica = sp.Symbol("C1")

    solucion_rhs = sp.simplify(
        (integral + constante_simbolica) / mu
    )

    solucion_general = sp.Eq(
        sp.Function("y")(x),
        solucion_rhs,
    )

    # --------------------------------------------------------
    # APLICAR LA CONDICIÓN INICIAL
    # --------------------------------------------------------

    solucion_particular = None
    valor_constante = None

    if usar_condicion:

        y0_simbolico = sp.nsimplify(y0)

        ecuacion_constante = sp.Eq(
            solucion_rhs.subs(x, x0_simbolico),
            y0_simbolico,
        )

        valores_constante = sp.solve(
            ecuacion_constante,
            constante_simbolica,
        )

        if len(valores_constante) != 1:
            raise ValueError(
                "No fue posible determinar una constante única "
                "con la condición inicial. Verifica los datos "
                "o elige otro punto."
            )

        valor_constante = valores_constante[0]

        solucion_particular = sp.Eq(
            sp.Function("y")(x),
            sp.simplify(
                solucion_rhs.subs(
                    constante_simbolica,
                    valor_constante,
                )
            ),
        )

        # Comprobar que la condición inicial se cumpla.
        comprobacion_inicial = sp.simplify(
            solucion_particular.rhs.subs(
                x,
                x0_simbolico,
            )
            - y0_simbolico
        )

        if comprobacion_inicial != 0:
            raise ValueError(
                "La solución particular no satisface "
                "la condición inicial después de sustituirla."
            )

    # --------------------------------------------------------
    # VERIFICAR LA SOLUCIÓN EN LA ECUACIÓN ORIGINAL
    # --------------------------------------------------------

    expresion_verificar = (
        solucion_particular.rhs
        if solucion_particular is not None
        else solucion_general.rhs
    )

    residuo_original = sp.simplify(
        expresion_original.subs(
            {
                derivada: sp.diff(
                    expresion_verificar,
                    x,
                ),
                y: expresion_verificar,
            },
            simultaneous=True,
        )
    )

    verificada = residuo_original == 0

    # Soluciones por tramos (|x|): sp.simplify no siempre reduce el
    # residuo a cero; se comprueba numéricamente en ambos tramos.
    if not verificada and residuo_original.has(sp.Abs, sp.Piecewise):
        verificada = residuo_es_cero_numericamente(residuo_original)

    # --------------------------------------------------------
    # DEVOLVER RESULTADOS
    # Se conservan las claves utilizadas por la interfaz.
    # --------------------------------------------------------

    return {
        "P": P,
        "Q": Q,
        "factor_integrante": mu,
        "integral": sp.simplify(integral),
        "solucion_general": solucion_general,
        "solucion_particular": solucion_particular,
        "constante": valor_constante,
        "verificada": verificada,
        "expresion": Q,
        "usar_condicion": usar_condicion,
        "coeficiente_derivada": coef_derivada,
        "expresion_original": expresion_original,
        "residuo_original": residuo_original,
        "verificacion_ecuacion_original": verificada,
        "dominio_punto_inicial_validado": usar_condicion,
        "restricciones_dominio": tuple(restricciones_dominio),
        "singularidades_x": tuple(singularidades),
        "supuestos": supuestos,
    }


# Nombre propio del método en este módulo.
resolver_factor_integrante = resolver_lineal
