
import sympy as sp

from src.core.parser import (
    x,
    y,
    interpretar_separable,
)


# ============================================================
# CONSTANTE DE INTEGRACIÓN
# ============================================================

C = sp.Symbol("C", real=True)


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def _simplificar(expresion):
    """
    Simplifica una expresión simbólica de manera segura.
    """
    try:
        expresion = sp.sympify(expresion)
        resultado = sp.simplify(expresion)
        resultado = sp.trigsimp(resultado)
        resultado = sp.factor(resultado)
        return sp.simplify(resultado)

    except (
        TypeError,
        ValueError,
        AttributeError,
        NotImplementedError,
    ):
        return expresion


def _es_cero(expresion):
    """
    Comprueba si una expresión simbólica equivale a cero.
    """
    try:
        resultado = _simplificar(expresion)

        if resultado == 0:
            return True

        comprobacion = resultado.equals(0)
        return comprobacion is True

    except (
        TypeError,
        ValueError,
        AttributeError,
        NotImplementedError,
    ):
        return False


def _contiene_integral_pendiente(expresion):
    """
    Detecta si SymPy dejó una integral sin resolver.
    """
    try:
        return sp.sympify(expresion).has(sp.Integral)

    except (TypeError, ValueError, AttributeError):
        return True


def _obtener_constantes_integracion(expresion):
    """
    Obtiene las constantes simbólicas de integración.
    Reconoce nombres como C, C1, C2 y C3.
    """
    if expresion is None:
        return []

    constantes = [
        simbolo
        for simbolo in expresion.free_symbols
        if simbolo not in (x, y)
        and (
            simbolo == C
            or str(simbolo).startswith("C")
        )
    ]

    return sorted(
        constantes,
        key=sp.default_sort_key,
    )


def _validar_valor_finito(valor, nombre):
    """
    Valida que un valor no sea infinito, indefinido o NaN.
    """
    valor = sp.sympify(valor)

    if valor.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
        raise ValueError(
            f"El valor de {nombre} está fuera del dominio permitido."
        )

    if valor.is_finite is False:
        raise ValueError(
            f"El valor de {nombre} debe ser finito."
        )

    return valor


def _obtener_expresion_implicita(solucion):
    """
    Convierte una igualdad implícita en una expresión igualada a cero.
    """
    if not isinstance(solucion, sp.Equality):
        return None

    funcion_y = sp.Function("y")
    y_funcion = funcion_y(x)

    expresion = solucion.lhs - solucion.rhs
    expresion = expresion.subs(y_funcion, y)

    return _simplificar(expresion)


# ============================================================
# SEPARAR VARIABLES
# ============================================================

def separar_variables(expresion):
    """
    Recibe el lado derecho de:

        dy/dx = F(x,y)

    y lo separa en:

        A(y) dy = B(x) dx
    """
    expresion = sp.sympify(expresion)

    if expresion.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
        raise ValueError(
            "La ecuación contiene valores indefinidos o infinitos."
        )

    separacion = sp.separatevars(
        expresion,
        symbols=[x, y],
        dict=True,
        force=True,
    )

    if not isinstance(separacion, dict):
        raise ValueError(
            "La ecuación no pudo separarse en funciones "
            "dependientes exclusivamente de x y de y."
        )

    coeficiente = separacion.get(
        "coeff",
        sp.Integer(1),
    )

    parte_x = separacion.get(
        x,
        sp.Integer(1),
    )

    parte_y = separacion.get(
        y,
        sp.Integer(1),
    )

    coeficiente = _simplificar(coeficiente)
    parte_x = _simplificar(parte_x)
    parte_y = _simplificar(parte_y)

    # --------------------------------------------------------
    # VALIDAR LA DEPENDENCIA DE LAS VARIABLES
    # --------------------------------------------------------

    if parte_x.has(y):
        raise ValueError(
            "La parte asociada a x todavía contiene la variable y."
        )

    if parte_y.has(x):
        raise ValueError(
            "La parte asociada a y todavía contiene la variable x."
        )

    if coeficiente.has(x) or coeficiente.has(y):
        raise ValueError(
            "El coeficiente común no puede depender de x ni de y."
        )

    # --------------------------------------------------------
    # COMPROBAR LA FACTORIZACIÓN
    # --------------------------------------------------------

    expresion_reconstruida = _simplificar(
        coeficiente * parte_x * parte_y
    )

    diferencia = _simplificar(
        expresion - expresion_reconstruida
    )

    if not _es_cero(diferencia):
        raise ValueError(
            "No fue posible comprobar la separación de variables."
        )

    if _es_cero(parte_y):
        raise ValueError(
            "La parte dependiente de y es cero. "
            "No se puede dividir entre ella."
        )

    # --------------------------------------------------------
    # ORGANIZAR LOS DOS LADOS
    # --------------------------------------------------------

    # F(x,y) = coeficiente * parte_x * parte_y
    #
    # 1/parte_y dy = coeficiente * parte_x dx

    lado_y = _simplificar(1 / parte_y)

    lado_x = _simplificar(
        coeficiente * parte_x
    )

    return {
        "coeficiente": coeficiente,
        "parte_x": parte_x,
        "parte_y": parte_y,
        "lado_x": lado_x,
        "lado_y": lado_y,
    }


# ============================================================
# BUSCAR SOLUCIONES CONSTANTES
# ============================================================

def buscar_soluciones_constantes(datos_separacion):
    """
    Busca soluciones constantes que pueden perderse al dividir
    la ecuación por una expresión dependiente de y.

    Ejemplo:

        dy/dx = y(1-y)

    Soluciones constantes:

        y = 0
        y = 1
    """
    if not isinstance(datos_separacion, dict):
        raise TypeError(
            "Los datos de separación deben estar en un diccionario."
        )

    if "parte_y" not in datos_separacion:
        raise ValueError(
            "No se encontró la parte dependiente de y."
        )

    parte_y = datos_separacion["parte_y"]

    try:
        soluciones = sp.solve(
            sp.Eq(parte_y, 0),
            y,
        )

        soluciones_validas = []

        for solucion in soluciones:
            solucion = _simplificar(solucion)

            if solucion.has(x):
                continue

            if solucion not in soluciones_validas:
                soluciones_validas.append(solucion)

        return soluciones_validas

    except (
        NotImplementedError,
        sp.PolynomialError,
        TypeError,
        ValueError,
        AttributeError,
    ):
        return []


# ============================================================
# VERIFICAR SOLUCIONES CONSTANTES
# ============================================================

def verificar_soluciones_constantes(expresion, soluciones):
    """
    Comprueba que cada solución constante satisfaga
    la ecuación diferencial original.
    """
    verificadas = []

    for valor in soluciones:
        try:
            residuo = _simplificar(
                expresion.subs(y, valor)
            )

            if _es_cero(residuo):
                if valor not in verificadas:
                    verificadas.append(valor)

        except (TypeError, ValueError, AttributeError):
            continue

    return verificadas


# ============================================================
# INTEGRAR AMBOS LADOS
# ============================================================

def _logaritmo_con_valor_absoluto(expresion):
    """
    Reemplaza ln(u) por ln|u| cuando u depende de x o de y.

    SymPy integra 1/u como log(u); la antiderivada correcta
    en los reales es ln|u|, válida también para u < 0.
    """
    return expresion.replace(
        lambda e: (
            isinstance(e, sp.log)
            and e.args[0].has(x, y)
            and not isinstance(e.args[0], sp.Abs)
        ),
        lambda e: sp.log(sp.Abs(e.args[0])),
    )


def integrar_lados(datos_separacion):
    """
    Integra:

        lado_y dy = lado_x dx

    Comprueba que SymPy pueda expresar ambas integrales
    sin dejar integrales pendientes.
    """
    if not isinstance(datos_separacion, dict):
        raise TypeError(
            "Los datos de separación deben estar en un diccionario."
        )

    if (
        "lado_y" not in datos_separacion
        or "lado_x" not in datos_separacion
    ):
        raise ValueError(
            "Faltan los lados de la ecuación separada."
        )

    lado_y = datos_separacion["lado_y"]
    lado_x = datos_separacion["lado_x"]

    integral_y = sp.integrate(
        lado_y,
        y,
    )

    integral_x = sp.integrate(
        lado_x,
        x,
    )

    if _contiene_integral_pendiente(integral_y):
        raise ValueError(
            "SymPy no pudo resolver la integral respecto a y."
        )

    if _contiene_integral_pendiente(integral_x):
        raise ValueError(
            "SymPy no pudo resolver la integral respecto a x."
        )

    integral_y = _logaritmo_con_valor_absoluto(
        _simplificar(integral_y)
    )
    integral_x = _logaritmo_con_valor_absoluto(
        _simplificar(integral_x)
    )

    ecuacion_integrada = sp.Eq(
        integral_y,
        integral_x + C,
    )

    return {
        "integral_y": integral_y,
        "integral_x": integral_x,
        "ecuacion_integrada": ecuacion_integrada,
    }


# ============================================================
# FUNCIONES POR TRAMOS (VALOR ABSOLUTO)
# ============================================================
#
# sp.dsolve (SymPy 1.14) integra mal algunas funciones por tramos:
# para dy/dx = |x| devuelve y = x²/2 + C, que es falso cuando x < 0.
# Por eso, si la ecuación contiene |·|, el programa calcula él mismo
# la antiderivada, la comprueba numéricamente en ambos lados de cada
# tramo y, si no la puede garantizar, rechaza la ecuación con un
# mensaje claro en lugar de mostrar una solución falsa.

FUNCIONES_POR_TRAMOS = (
    sp.Abs,
    sp.sign,
    sp.Piecewise,
    sp.Heaviside,
    sp.Max,
    sp.Min,
)

MENSAJE_TRAMOS_Y = (
    "La ecuación contiene un valor absoluto (o una función por tramos) "
    "que depende de y. Su solución cambia según el signo de y, y el "
    "programa no la resuelve automáticamente para no mostrar una "
    "solución incorrecta. Resuélvela por casos: por ejemplo, para "
    "dy/dx = |y| escribe dy/dx = y (cuando y > 0) o dy/dx = -y "
    "(cuando y < 0)."
)

MENSAJE_TRAMOS_X = (
    "La ecuación contiene un valor absoluto (o una función por tramos) "
    "cuya integral el programa no puede garantizar en todos los tramos. "
    "Para no mostrar una solución incorrecta, resuélvela por intervalos: "
    "por ejemplo, para |x| escribe x (cuando x > 0) o -x (cuando x < 0)."
)


def contiene_funcion_por_tramos(expresion):
    """True si la expresión contiene |·|, sign, Piecewise, máx o mín."""
    try:
        return sp.sympify(expresion).has(*FUNCIONES_POR_TRAMOS)
    except (TypeError, ValueError, sp.SympifyError):
        return False


def _evaluar_real(expresion, valor):
    """Valor real y finito de expresion(x = valor), o None."""
    try:
        resultado = complex(sp.N(expresion.subs(x, valor), 20))
    except (TypeError, ValueError, ZeroDivisionError):
        return None

    if (
        resultado != resultado
        or abs(resultado) == float("inf")
        or abs(resultado.imag) > 1e-9
    ):
        return None

    return resultado.real


def _antiderivada_es_correcta(antiderivada, integrando):
    """
    Comprueba numéricamente que antiderivada' = integrando en puntos
    de los dos lados de cada tramo (−8 ≤ x ≤ 8) y que la antiderivada
    no salta (es continua) donde el integrando está definido.
    """
    puntos = [
        sp.Rational(k, 7) + sp.Rational(1, 113)
        for k in range(-56, 57)
    ]
    h = 1e-6
    comprobados = 0

    for punto in puntos:
        valor_f = _evaluar_real(integrando, punto)

        if valor_f is None:
            continue

        izquierda = _evaluar_real(antiderivada, punto - sp.Float(h, 30))
        derecha = _evaluar_real(antiderivada, punto + sp.Float(h, 30))

        if izquierda is None or derecha is None:
            return False

        derivada = (derecha - izquierda) / (2 * h)

        if abs(derivada - valor_f) > 1e-4 * max(1.0, abs(valor_f)):
            return False

        comprobados += 1

    if comprobados < 10:
        return False

    # Continuidad: entre puntos vecinos el cambio debe ser pequeño.
    valores = [
        (punto, _evaluar_real(antiderivada, punto))
        for punto in puntos
    ]
    for (p1, v1), (p2, v2) in zip(valores, valores[1:]):
        if v1 is None or v2 is None:
            continue
        pendiente_max = max(
            abs(_evaluar_real(integrando, p) or 0.0)
            for p in (p1, (p1 + p2) / 2, p2)
        )
        if abs(v2 - v1) > 2 * pendiente_max * float(p2 - p1) + 1e-6:
            return False

    return True


def antiderivada_por_tramos(integrando):
    """
    Calcula ∫ integrando dx cuando contiene |u(x)|.

    Si integrando = |u(x)|·h(x) y u cambia de signo en una sola raíz
    real r, se usa

        ∫ |u|·h dx = (|u|/u) · ∫_r^x u·h dt,

    que es continua y, para |x|, da x·|x|/2. Si no, se usa la integral
    por tramos de SymPy. Solo se acepta un resultado que pase la
    comprobación numérica; si ninguno la pasa, se lanza ValueError.
    """
    integrando = sp.sympify(integrando)
    candidatos = []

    absolutos = integrando.atoms(sp.Abs)

    if len(absolutos) == 1 and not integrando.has(
        sp.sign, sp.Piecewise, sp.Heaviside, sp.Max, sp.Min
    ):
        absoluto = next(iter(absolutos))
        u = absoluto.args[0]
        h = sp.simplify(integrando / absoluto)

        if not h.has(sp.Abs) and u.is_polynomial(x):
            try:
                raices = sorted(
                    set(sp.Poly(u, x).real_roots())
                )
            except (sp.PolynomialError, NotImplementedError):
                raices = None

            t = sp.Dummy("t", real=True)

            if raices is not None and len(raices) == 1:
                raiz = raices[0]
                g = sp.integrate((u * h).subs(x, t), (t, raiz, x))

                if not _contiene_integral_pendiente(g):
                    candidatos.append(
                        sp.factor(sp.simplify(g)) * absoluto / u
                    )

            elif raices == []:
                # u no cambia de signo: |u| = ±u en toda la recta.
                signo = sp.sign(u.subs(x, 0))
                g = sp.integrate(signo * u * h, x)

                if not _contiene_integral_pendiente(g):
                    candidatos.append(sp.simplify(g))

    try:
        integral_sympy = sp.integrate(integrando, x)

        if not _contiene_integral_pendiente(integral_sympy):
            candidatos.append(integral_sympy)
    except (NotImplementedError, ValueError, TypeError):
        pass

    for candidato in candidatos:
        if _antiderivada_es_correcta(candidato, integrando):
            return candidato

    raise ValueError(MENSAJE_TRAMOS_X)


def _ramas_con_tramos(parte_y, antiderivada, condicion=None):
    """
    Resuelve dy/dx = F'(x)·g(y) con el cambio s = F(x):
    dy/ds = g(y) es una ecuación autónoma sin valor absoluto; su
    solución y = Φ(s) da y = Φ(F(x)).
    """
    s = sp.Symbol("s", real=True)
    funcion_aux = sp.Function("y")
    ecuacion_aux = sp.Eq(
        funcion_aux(s).diff(s),
        parte_y.subs(y, funcion_aux(s)),
    )

    argumentos = {}

    if condicion is not None:
        x0, y0 = condicion
        argumentos["ics"] = {funcion_aux(antiderivada.subs(x, x0)): y0}

    solucion = sp.dsolve(ecuacion_aux, funcion_aux(s), **argumentos)

    if not isinstance(solucion, (list, tuple)):
        solucion = [solucion]

    ramas = []

    for rama in solucion:
        if not isinstance(rama, sp.Equality):
            continue

        lado_derecho = rama.rhs.subs(s, antiderivada)

        if rama.lhs == funcion_aux(s):
            ramas.append(sp.Eq(funcion_aux(x), lado_derecho))
        else:
            ramas.append(
                sp.Eq(rama.lhs.subs(s, antiderivada)
                      .subs(funcion_aux(s), funcion_aux(x)),
                      lado_derecho)
            )

    ramas_reales = [rama for rama in ramas if not rama.rhs.has(sp.I)]

    return ramas_reales or ramas


def _verificar_numericamente(expresion, solucion):
    """
    Verificación numérica de y = S(x) para ecuaciones con |·|:
    compara S'(x) con F(x, S(x)) en puntos de los dos lados de cada
    tramo, donde S está definida.
    """
    funcion_y = sp.Function("y")

    if (
        not isinstance(solucion, sp.Equality)
        or solucion.lhs not in (funcion_y(x), y)
    ):
        return False

    lado_derecho = expresion.subs(y, solucion.rhs)

    return _antiderivada_es_correcta(solucion.rhs, lado_derecho)


# ============================================================
# CREAR ECUACIÓN DIFERENCIAL PARA SYMPY
# ============================================================

def crear_ecuacion_diferencial(expresion):
    """
    Convierte:

        dy/dx = F(x,y)

    en una ecuación que SymPy pueda procesar mediante dsolve().
    """
    funcion_y = sp.Function("y")
    y_funcion = funcion_y(x)

    lado_derecho = expresion.subs(
        y,
        y_funcion,
    )

    ecuacion = sp.Eq(
        sp.diff(y_funcion, x),
        lado_derecho,
    )

    return funcion_y, ecuacion


# ============================================================
# SOLUCIÓN GENERAL
# ============================================================

def resolver_general(expresion, todas=False):
    """
    Obtiene la solución general de la ecuación diferencial.

    Con todas=True devuelve la lista de todas las ramas
    explícitas que entrega dsolve (por ejemplo, y = ±sqrt(...)).
    """
    funcion_y, ecuacion = crear_ecuacion_diferencial(
        expresion
    )

    try:
        solucion = sp.dsolve(
            ecuacion,
            funcion_y(x),
        )

        if isinstance(solucion, (list, tuple)):
            ramas = [
                rama for rama in solucion
                if isinstance(rama, sp.Equality)
            ]
        elif isinstance(solucion, sp.Equality):
            ramas = [solucion]
        else:
            ramas = []

        # Se prefieren las ramas reales: SymPy a veces devuelve también
        # raíces con la unidad imaginaria (por ejemplo, y = ±i·(...)^(1/4)).
        ramas_reales = [rama for rama in ramas if not rama.rhs.has(sp.I)]

        if ramas_reales:
            ramas = ramas_reales

        if todas:
            return ramas

        return ramas[0] if ramas else None

    except (
        NotImplementedError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        sp.SympifyError,
    ):
        return [] if todas else None


# ============================================================
# CALCULAR CONSTANTE DE INTEGRACIÓN
# ============================================================

def calcular_constante(
    integral_y,
    integral_x,
    x0,
    y0,
):
    """
    Aplica:

        y(x0) = y0

    sobre la solución integrada:

        Integral_y = Integral_x + C

    y calcula C.
    """
    valor_x0 = _validar_valor_finito(
        sp.nsimplify(x0),
        "x0",
    )

    valor_y0 = _validar_valor_finito(
        sp.nsimplify(y0),
        "y0",
    )

    izquierda_condicion = _simplificar(
        integral_y.subs(
            y,
            valor_y0,
        )
    )

    derecha_sin_c = _simplificar(
        integral_x.subs(
            x,
            valor_x0,
        )
    )

    _validar_valor_finito(
        izquierda_condicion,
        "la integral evaluada en y0",
    )

    _validar_valor_finito(
        derecha_sin_c,
        "la integral evaluada en x0",
    )

    ecuacion_constante = sp.Eq(
        izquierda_condicion,
        derecha_sin_c + C,
    )

    soluciones_c = sp.solve(
        ecuacion_constante,
        C,
    )

    if len(soluciones_c) != 1:
        raise ValueError(
            "No fue posible determinar una constante única "
            "con la condición inicial indicada."
        )

    valor_c = _simplificar(
        soluciones_c[0]
    )

    return {
        "x0": valor_x0,
        "y0": valor_y0,
        "lado_izquierdo": izquierda_condicion,
        "lado_derecho_sin_c": derecha_sin_c,
        "ecuacion_constante": ecuacion_constante,
        "valor_c": valor_c,
    }


# ============================================================
# CALCULAR CONDICIÓN DESDE LA SOLUCIÓN GENERAL
# ============================================================

def _calcular_condicion_desde_solucion(
    solucion_general,
    x0,
    y0,
):
    """
    Calcula la constante utilizando la solución general
    cuando el procedimiento de separación presenta
    una singularidad en el punto inicial.
    """
    if (
        solucion_general is None
        or not isinstance(solucion_general, sp.Equality)
    ):
        raise ValueError(
            "No existe una solución general explícita "
            "para calcular la constante."
        )

    valor_x0 = _validar_valor_finito(
        sp.nsimplify(x0),
        "x0",
    )

    valor_y0 = _validar_valor_finito(
        sp.nsimplify(y0),
        "y0",
    )

    rhs = solucion_general.rhs

    constantes = _obtener_constantes_integracion(rhs)

    if len(constantes) != 1:
        raise ValueError(
            "No se encontró una única constante de integración."
        )

    constante = constantes[0]

    ecuacion = sp.Eq(
        rhs.subs(x, valor_x0),
        valor_y0,
    )

    soluciones = sp.solve(
        ecuacion,
        constante,
    )

    if len(soluciones) != 1:
        raise ValueError(
            "La condición inicial no determina una constante única."
        )

    valor_c = _simplificar(soluciones[0])

    return {
        "x0": valor_x0,
        "y0": valor_y0,
        "lado_izquierdo": valor_y0,
        "lado_derecho_sin_c": _simplificar(
            rhs.subs(
                constante,
                0,
            ).subs(
                x,
                valor_x0,
            )
        ),
        "ecuacion_constante": ecuacion,
        "valor_c": valor_c,
    }


# ============================================================
# CREAR DATOS DE CONDICIÓN PARA SOLUCIÓN CONSTANTE
# ============================================================

def _crear_condicion_constante(x0, y0):
    """
    Prepara los datos que consume la interfaz cuando
    la condición inicial corresponde a una solución constante.

    En este caso no se necesita calcular C.
    """
    valor_x0 = _validar_valor_finito(
        sp.nsimplify(x0),
        "x0",
    )

    valor_y0 = _validar_valor_finito(
        sp.nsimplify(y0),
        "y0",
    )

    simbolo_no_aplica = sp.Symbol("No_aplica")

    return {
        "x0": valor_x0,
        "y0": valor_y0,
        "lado_izquierdo": valor_y0,
        "lado_derecho_sin_c": valor_y0,
        "ecuacion_constante": sp.Eq(
            valor_y0,
            valor_y0,
        ),
        "valor_c": simbolo_no_aplica,
    }


# ============================================================
# SOLUCIÓN PARTICULAR
# ============================================================

def resolver_particular(
    expresion,
    x0,
    y0,
):
    """
    Obtiene una solución particular usando la condición inicial.

    Primero intenta resolver directamente mediante:

        dsolve(ics={...})

    Si falla, utiliza la solución general y calcula
    la constante de integración.
    """
    funcion_y, ecuacion = crear_ecuacion_diferencial(
        expresion
    )

    valor_x0 = _validar_valor_finito(
        sp.nsimplify(x0),
        "x0",
    )

    valor_y0 = _validar_valor_finito(
        sp.nsimplify(y0),
        "y0",
    )

    # ========================================================
    # INTENTO 1: DSOLVE CON CONDICIÓN INICIAL
    # ========================================================

    try:
        solucion = sp.dsolve(
            ecuacion,
            funcion_y(x),
            ics={
                funcion_y(valor_x0): valor_y0,
            },
        )

        if isinstance(solucion, (list, tuple)):
            solucion = solucion[0] if solucion else None

        if (
            solucion is not None
            and isinstance(solucion, sp.Equality)
        ):
            return solucion

    except (
        NotImplementedError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
    ):
        pass

    # ========================================================
    # INTENTO 2: SOLUCIÓN GENERAL Y CONSTANTE
    # ========================================================

    try:
        solucion_general = resolver_general(expresion)

        if (
            solucion_general is None
            or not isinstance(solucion_general, sp.Equality)
        ):
            return None

        rhs = solucion_general.rhs

        constantes = _obtener_constantes_integracion(rhs)

        if not constantes:
            return solucion_general

        if len(constantes) != 1:
            return None

        constante = constantes[0]

        ecuacion_constante = sp.Eq(
            rhs.subs(x, valor_x0),
            valor_y0,
        )

        valores_constante = sp.solve(
            ecuacion_constante,
            constante,
        )

        if len(valores_constante) != 1:
            return None

        valor_constante = valores_constante[0]

        rhs_particular = _simplificar(
            rhs.subs(
                constante,
                valor_constante,
            )
        )

        return sp.Eq(
            funcion_y(x),
            rhs_particular,
        )

    except (
        NotImplementedError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
    ):
        return None


# ============================================================
# VERIFICAR SOLUCIÓN
# ============================================================

def verificar_solucion(
    expresion,
    solucion,
):
    """
    Comprueba que la solución satisfaga la ecuación original.

    Para una solución explícita:

        y(x) = S(x)

    comprueba:

        S'(x) = F(x,S(x))

    Para una solución implícita:

        G(x,y) = 0

    utiliza derivación implícita:

        dy/dx = -G_x/G_y

    y compara el resultado con F(x,y).
    """
    if solucion is None:
        return False

    try:
        if isinstance(solucion, (list, tuple)):
            if not solucion:
                return False

            solucion = solucion[0]

        if not isinstance(solucion, sp.Equality):
            return False

        funcion_y = sp.Function("y")
        y_funcion = funcion_y(x)

        # ----------------------------------------------------
        # CASO 1: SOLUCIÓN EXPLÍCITA y(x) = S(x)
        # ----------------------------------------------------

        if solucion.lhs == y_funcion:
            expresion_solucion = solucion.rhs

            derivada = sp.diff(
                expresion_solucion,
                x,
            )

            lado_derecho = expresion.subs(
                y,
                expresion_solucion,
            )

            diferencia = _simplificar(
                derivada - lado_derecho
            )

            return _es_cero(diferencia)

        if solucion.lhs == y:
            expresion_solucion = solucion.rhs

            derivada = sp.diff(
                expresion_solucion,
                x,
            )

            lado_derecho = expresion.subs(
                y,
                expresion_solucion,
            )

            return _es_cero(
                derivada - lado_derecho
            )

        # ----------------------------------------------------
        # CASO 2: SOLUCIÓN IMPLÍCITA G(x,y) = 0
        # ----------------------------------------------------

        relacion = _obtener_expresion_implicita(solucion)

        if relacion is None:
            return False

        derivada_x = sp.diff(
            relacion,
            x,
        )

        derivada_y = sp.diff(
            relacion,
            y,
        )

        if _es_cero(derivada_y):
            return False

        derivada_implicita = _simplificar(
            -derivada_x / derivada_y
        )

        diferencia = _simplificar(
            derivada_implicita - expresion
        )

        return _es_cero(diferencia)

    except (
        ValueError,
        TypeError,
        AttributeError,
        NotImplementedError,
        ZeroDivisionError,
        sp.SympifyError,
    ):
        return False


# ============================================================
# VERIFICAR CONDICIÓN INICIAL
# ============================================================

def _verificar_condicion_inicial(solucion, x0, y0):
    """
    Comprueba que una solución particular satisfaga y(x0) = y0.

    Funciona con soluciones explícitas e implícitas.
    """
    if solucion is None or not isinstance(solucion, sp.Equality):
        return False

    try:
        valor_x0 = sp.nsimplify(x0)
        valor_y0 = sp.nsimplify(y0)

        funcion_y = sp.Function("y")
        y_funcion = funcion_y(x)

        if solucion.lhs == y_funcion:
            valor_obtenido = solucion.rhs.subs(
                x,
                valor_x0,
            )

            return _es_cero(
                valor_obtenido - valor_y0
            )

        if solucion.lhs == y:
            valor_obtenido = solucion.rhs.subs(
                x,
                valor_x0,
            )

            return _es_cero(
                valor_obtenido - valor_y0
            )

        relacion = _obtener_expresion_implicita(solucion)

        if relacion is None:
            return False

        residuo = relacion.subs({
            x: valor_x0,
            y: valor_y0,
        })

        return _es_cero(residuo)

    except (
        ValueError,
        TypeError,
        AttributeError,
        NotImplementedError,
    ):
        return False


# ============================================================
# RESOLVER VARIABLES SEPARABLES
# ============================================================

def resolver_separable(
    texto,
    usar_condicion=False,
    x0=0,
    y0=1,
):
    """
    Función principal del módulo.

    Ejecuta:

    1. Interpretación.
    2. Separación.
    3. Búsqueda de soluciones constantes.
    4. Verificación de soluciones constantes.
    5. Integración.
    6. Solución general.
    7. Condición inicial.
    8. Solución particular.
    9. Verificación.

    Conserva las claves del diccionario de resultados
    que consume la interfaz de VanessaEDO.
    """
    if not isinstance(usar_condicion, bool):
        raise TypeError(
            "El parámetro usar_condicion debe ser True o False."
        )

    if not isinstance(texto, str) or not texto.strip():
        raise ValueError(
            "Debes ingresar una ecuación diferencial."
        )

    # ========================================================
    # PASO 1. INTERPRETAR
    # ========================================================

    datos_parser = interpretar_separable(texto)

    if not isinstance(datos_parser, dict):
        raise ValueError(
            "El parser no devolvió los datos esperados."
        )

    claves_necesarias = (
        "expresion",
        "texto_original",
        "texto_normalizado",
        "forma_estandar",
    )

    for clave in claves_necesarias:
        if clave not in datos_parser:
            raise ValueError(
                f"El parser no devolvió el dato requerido: {clave}."
            )

    expresion = sp.sympify(
        datos_parser["expresion"]
    )

    # ========================================================
    # PASO 2. SEPARAR VARIABLES
    # ========================================================

    separacion = separar_variables(expresion)

    # Valor absoluto u otra función por tramos: se resuelve con la
    # antiderivada comprobada por tramos (ver antiderivada_por_tramos).
    por_tramos = contiene_funcion_por_tramos(expresion)

    if por_tramos and (
        contiene_funcion_por_tramos(separacion["parte_y"])
        or contiene_funcion_por_tramos(separacion["coeficiente"])
    ):
        raise ValueError(MENSAJE_TRAMOS_Y)

    # ========================================================
    # PASO 3. BUSCAR SOLUCIONES CONSTANTES
    # ========================================================

    soluciones_constantes = buscar_soluciones_constantes(
        separacion
    )

    # ========================================================
    # PASO 4. VERIFICAR SOLUCIONES CONSTANTES
    # ========================================================

    soluciones_constantes_verificadas = (
        verificar_soluciones_constantes(
            expresion,
            soluciones_constantes,
        )
    )

    # ========================================================
    # PASO 5. INTEGRAR AMBOS LADOS
    # ========================================================

    if por_tramos:
        integral_y = sp.integrate(separacion["lado_y"], y)

        if _contiene_integral_pendiente(integral_y):
            raise ValueError(
                "SymPy no pudo resolver la integral respecto a y."
            )

        integral_y = _logaritmo_con_valor_absoluto(
            _simplificar(integral_y)
        )
        integral_x = antiderivada_por_tramos(separacion["lado_x"])

        integrales = {
            "integral_y": integral_y,
            "integral_x": integral_x,
            "ecuacion_integrada": sp.Eq(integral_y, integral_x + C),
        }
    else:
        integrales = integrar_lados(separacion)

    # ========================================================
    # PASO 6. SOLUCIÓN GENERAL
    # ========================================================

    if por_tramos:
        try:
            soluciones_generales = _ramas_con_tramos(
                separacion["parte_y"],
                integrales["integral_x"],
            )
        except (NotImplementedError, ValueError, TypeError):
            soluciones_generales = []
    else:
        soluciones_generales = resolver_general(expresion, todas=True)

    if soluciones_generales:
        solucion_general = soluciones_generales[0]
    else:
        # Se conserva la ecuación integrada como solución
        # implícita cuando dsolve no obtiene una solución.
        solucion_general = integrales["ecuacion_integrada"]
        soluciones_generales = [solucion_general]

    # ========================================================
    # CONSTRUIR RESULTADO BASE
    # ========================================================

    resultado = {
        "texto_original": datos_parser["texto_original"],
        "texto_normalizado": datos_parser["texto_normalizado"],
        "forma_estandar": datos_parser["forma_estandar"],

        "expresion": expresion,

        "coeficiente": separacion["coeficiente"],
        "parte_x": separacion["parte_x"],
        "parte_y": separacion["parte_y"],

        "lado_y": separacion["lado_y"],
        "lado_x": separacion["lado_x"],

        "integral_y": integrales["integral_y"],
        "integral_x": integrales["integral_x"],
        "ecuacion_integrada": integrales["ecuacion_integrada"],

        "soluciones_constantes": soluciones_constantes,
        "soluciones_constantes_verificadas": (
            soluciones_constantes_verificadas
        ),

        "solucion_general": solucion_general,
        "soluciones_generales": soluciones_generales,

        "usar_condicion": usar_condicion,
        "condicion": None,
        "solucion_particular": None,

        "verificada": False,
    }

    # ========================================================
    # PASO 7. CONDICIÓN INICIAL
    # ========================================================

    if usar_condicion:

        valor_x0 = _validar_valor_finito(
            sp.nsimplify(x0),
            "x0",
        )

        valor_y0 = _validar_valor_finito(
            sp.nsimplify(y0),
            "y0",
        )

        # ----------------------------------------------------
        # COMPROBAR SI LA CONDICIÓN INICIAL ES UNA SOLUCIÓN
        # CONSTANTE
        # ----------------------------------------------------

        es_solucion_constante = any(
            _es_cero(valor_y0 - constante)
            for constante in soluciones_constantes_verificadas
        )

        if es_solucion_constante:

            # No se calcula C porque la solución es constante.
            datos_condicion = _crear_condicion_constante(
                valor_x0,
                valor_y0,
            )

            solucion_particular = sp.Eq(
                sp.Function("y")(x),
                valor_y0,
            )

        else:

            # ------------------------------------------------
            # OBTENER SOLUCIÓN PARTICULAR
            # ------------------------------------------------

            if por_tramos:
                try:
                    ramas = _ramas_con_tramos(
                        separacion["parte_y"],
                        integrales["integral_x"],
                        (valor_x0, valor_y0),
                    )
                    solucion_particular = ramas[0] if ramas else None
                except (NotImplementedError, ValueError, TypeError):
                    solucion_particular = None
            else:
                solucion_particular = resolver_particular(
                    expresion,
                    valor_x0,
                    valor_y0,
                )

            if solucion_particular is None:
                raise ValueError(
                    "No fue posible obtener una solución particular "
                    "con la condición inicial indicada."
                )

            # ------------------------------------------------
            # CALCULAR CONSTANTE
            # ------------------------------------------------

            try:
                datos_condicion = calcular_constante(
                    integrales["integral_y"],
                    integrales["integral_x"],
                    valor_x0,
                    valor_y0,
                )

            except (
                ValueError,
                TypeError,
                NotImplementedError,
                ZeroDivisionError,
                AttributeError,
            ):
                # Si la separación presenta una singularidad
                # en el punto inicial, intentar obtener C
                # desde la solución general.
                try:
                    datos_condicion = (
                        _calcular_condicion_desde_solucion(
                            resolver_general(expresion),
                            valor_x0,
                            valor_y0,
                        )
                    )

                except (
                    ValueError,
                    TypeError,
                    NotImplementedError,
                    AttributeError,
                ):
                    # La solución particular puede existir aunque
                    # la constante no se pueda expresar mediante
                    # la forma general obtenida por SymPy.
                    datos_condicion = {
                        "x0": valor_x0,
                        "y0": valor_y0,
                        "lado_izquierdo": None,
                        "lado_derecho_sin_c": None,
                        "ecuacion_constante": None,
                        "valor_c": None,
                    }

        # ----------------------------------------------------
        # GUARDAR RESULTADOS
        # ----------------------------------------------------

        resultado["condicion"] = datos_condicion

        resultado["solucion_particular"] = solucion_particular

        # ----------------------------------------------------
        # VERIFICAR SOLUCIÓN PARTICULAR Y CONDICIÓN INICIAL
        # ----------------------------------------------------

        verificacion_ecuacion = verificar_solucion(
            expresion,
            solucion_particular,
        )

        verificacion_condicion = _verificar_condicion_inicial(
            solucion_particular,
            valor_x0,
            valor_y0,
        )

        if por_tramos and not verificacion_ecuacion:
            verificacion_ecuacion = _verificar_numericamente(
                expresion,
                solucion_particular,
            )

        resultado["verificada"] = (
            verificacion_ecuacion and verificacion_condicion
        )

    else:

        # ====================================================
        # VERIFICAR SOLUCIÓN GENERAL
        # ====================================================

        resultado["verificada"] = verificar_solucion(
            expresion,
            solucion_general,
        )

        if por_tramos and not resultado["verificada"]:
            resultado["verificada"] = _verificar_numericamente(
                expresion,
                solucion_general.subs(C, 1).subs(
                    sp.Symbol("C1"), 1
                ),
            )

    # Con funciones por tramos no se muestra una solución que no se
    # haya podido comprobar: es preferible un mensaje claro.
    if por_tramos and not resultado["verificada"]:
        raise ValueError(MENSAJE_TRAMOS_X)

    return resultado
