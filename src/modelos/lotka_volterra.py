
"""
MODELO MATEMÁTICO DE LOTKA-VOLTERRA
Sistema depredador-presa.

Este módulo permite:
- Representar matemáticamente la interacción entre presas y depredadores.
- Validar los parámetros y las condiciones iniciales.
- Resolver el sistema mediante Runge-Kutta de cuarto orden (RK4).
- Analizar el comportamiento de las poblaciones.
- Calcular los puntos de equilibrio.
- Obtener información descriptiva del modelo.

Modelo matemático:

    dP/dt = alpha*P - beta*P*D
    dD/dt = delta*P*D - gamma*D

Donde:
    P = población de presas.
    D = población de depredadores.
    alpha = tasa natural de crecimiento de las presas.
    beta = tasa de interacción entre presas y depredadores.
    delta = tasa de crecimiento de depredadores por consumo.
    gamma = tasa natural de mortalidad de depredadores.
"""

import numpy as np


# ============================================================
# CONSTANTES DEL MODELO
# ============================================================

MINIMO_PASOS = 100
MAXIMO_PASOS = 100000

# Tolerancia para operaciones numéricas.
TOLERANCIA = 1e-12


# ============================================================
# VALIDACIÓN DE VALORES NUMÉRICOS
# ============================================================

def _convertir_numero(valor, nombre):
    """
    Convierte un valor a float y verifica que sea finito.

    Evita aceptar valores como:
    - None
    - Texto no numérico
    - NaN
    - Infinito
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


def _validar_parametros_modelo(alpha, beta, delta, gamma):
    """
    Comprueba que los parámetros del modelo sean finitos
    y no negativos.
    """

    parametros = {
        "alpha": alpha,
        "beta": beta,
        "delta": delta,
        "gamma": gamma,
    }

    parametros_validos = {}

    for nombre, valor in parametros.items():
        numero = _convertir_numero(valor, nombre)

        if numero < 0:
            raise ValueError(
                f"El parámetro {nombre} no puede ser negativo."
            )

        parametros_validos[nombre] = numero

    return parametros_validos


# ============================================================
# ECUACIONES DIFERENCIALES DEL MODELO
# ============================================================

def derivadas_lotka_volterra(
    presas,
    depredadores,
    alpha,
    beta,
    delta,
    gamma,
):
    """
    Calcula las derivadas del sistema depredador-presa.

    Ecuaciones:

        dP/dt = alpha*P - beta*P*D

        dD/dt = delta*P*D - gamma*D

    Parámetros:
        presas: población de presas.
        depredadores: población de depredadores.
        alpha: crecimiento natural de las presas.
        beta: interacción entre ambas poblaciones.
        delta: crecimiento de depredadores por consumo.
        gamma: mortalidad natural de depredadores.

    Retorna:
        Tupla con las derivadas de presas y depredadores.
    """

    P = float(presas)
    D = float(depredadores)

    parametros = _validar_parametros_modelo(
        alpha,
        beta,
        delta,
        gamma,
    )

    alpha = parametros["alpha"]
    beta = parametros["beta"]
    delta = parametros["delta"]
    gamma = parametros["gamma"]

    d_presas = alpha * P - beta * P * D

    d_depredadores = delta * P * D - gamma * D

    return d_presas, d_depredadores


# ============================================================
# VALIDACIÓN DE PARÁMETROS Y CONDICIONES INICIALES
# ============================================================

def validar_parametros(
    alpha,
    beta,
    delta,
    gamma,
    presas0,
    depredadores0,
    tiempo_final,
    pasos,
):
    """
    Valida todos los datos necesarios para ejecutar
    una simulación de Lotka-Volterra.

    Reglas:
        - Los parámetros deben ser no negativos.
        - Las poblaciones iniciales deben ser no negativas.
        - El tiempo final debe ser mayor que cero.
        - La cantidad de pasos debe ser un entero.
        - Se permiten entre 100 y 100000 pasos.

    Retorna:
        True cuando todos los datos son válidos.
    """

    parametros = _validar_parametros_modelo(
        alpha,
        beta,
        delta,
        gamma,
    )

    presas0 = _convertir_numero(
        presas0,
        "población inicial de presas",
    )

    depredadores0 = _convertir_numero(
        depredadores0,
        "población inicial de depredadores",
    )

    tiempo_final = _convertir_numero(
        tiempo_final,
        "tiempo final",
    )

    if presas0 < 0:
        raise ValueError(
            "La población inicial de presas no puede ser negativa."
        )

    if depredadores0 < 0:
        raise ValueError(
            "La población inicial de depredadores no puede ser negativa."
        )

    if tiempo_final <= 0:
        raise ValueError(
            "El tiempo final debe ser mayor que cero."
        )

    try:
        pasos_numericos = float(pasos)
        cantidad_pasos = int(pasos_numericos)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(
            "La cantidad de pasos debe ser un número entero."
        ) from error

    if (
        not np.isfinite(pasos_numericos)
        or pasos_numericos != cantidad_pasos
    ):
        raise ValueError(
            "La cantidad de pasos debe ser un número entero."
        )

    if cantidad_pasos < MINIMO_PASOS:
        raise ValueError(
            f"La simulación debe utilizar como mínimo "
            f"{MINIMO_PASOS} pasos."
        )

    if cantidad_pasos > MAXIMO_PASOS:
        raise ValueError(
            f"La simulación no puede superar los "
            f"{MAXIMO_PASOS} pasos."
        )

    return True


# ============================================================
# MÉTODO NUMÉRICO RUNGE-KUTTA DE CUARTO ORDEN
# ============================================================

def simular_lotka_volterra(
    alpha=0.10,
    beta=0.02,
    delta=0.01,
    gamma=0.10,
    presas0=40,
    depredadores0=9,
    tiempo_final=80,
    pasos=1200,
):
    """
    Resuelve el sistema depredador-presa utilizando
    el método Runge-Kutta de cuarto orden (RK4).

    Parámetros predeterminados:
        alpha = 0.10
        beta = 0.02
        delta = 0.01
        gamma = 0.10
        presas0 = 40
        depredadores0 = 9
        tiempo_final = 80
        pasos = 1200

    Retorna un diccionario con:
        tiempo
        presas
        depredadores
        parametros
        iniciales
    """

    # --------------------------------------------------------
    # 1. VALIDAR DATOS
    # --------------------------------------------------------

    validar_parametros(
        alpha,
        beta,
        delta,
        gamma,
        presas0,
        depredadores0,
        tiempo_final,
        pasos,
    )

    alpha = float(alpha)
    beta = float(beta)
    delta = float(delta)
    gamma = float(gamma)

    presas0 = float(presas0)
    depredadores0 = float(depredadores0)

    tiempo_final = float(tiempo_final)
    pasos = int(pasos)

    # --------------------------------------------------------
    # 2. CONSTRUIR EL VECTOR DE TIEMPO
    # --------------------------------------------------------

    tiempo = np.linspace(
        0.0,
        tiempo_final,
        pasos,
    )

    dt = tiempo[1] - tiempo[0]

    # --------------------------------------------------------
    # 3. CREAR ARREGLOS PARA LAS POBLACIONES
    # --------------------------------------------------------

    presas = np.zeros(
        pasos,
        dtype=float,
    )

    depredadores = np.zeros(
        pasos,
        dtype=float,
    )

    presas[0] = presas0
    depredadores[0] = depredadores0

    # --------------------------------------------------------
    # 4. APLICAR RUNGE-KUTTA DE CUARTO ORDEN
    # --------------------------------------------------------

    for i in range(pasos - 1):

        P = presas[i]
        D = depredadores[i]

        # K1: pendiente inicial.
        k1_P, k1_D = derivadas_lotka_volterra(
            P,
            D,
            alpha,
            beta,
            delta,
            gamma,
        )

        # K2: pendiente en el punto medio.
        k2_P, k2_D = derivadas_lotka_volterra(
            P + 0.5 * dt * k1_P,
            D + 0.5 * dt * k1_D,
            alpha,
            beta,
            delta,
            gamma,
        )

        # K3: segunda aproximación del punto medio.
        k3_P, k3_D = derivadas_lotka_volterra(
            P + 0.5 * dt * k2_P,
            D + 0.5 * dt * k2_D,
            alpha,
            beta,
            delta,
            gamma,
        )

        # K4: pendiente al final del intervalo.
        k4_P, k4_D = derivadas_lotka_volterra(
            P + dt * k3_P,
            D + dt * k3_D,
            alpha,
            beta,
            delta,
            gamma,
        )

        # Actualizar población de presas.
        nueva_P = P + (dt / 6.0) * (
            k1_P
            + 2.0 * k2_P
            + 2.0 * k3_P
            + k4_P
        )

        # Actualizar población de depredadores.
        nueva_D = D + (dt / 6.0) * (
            k1_D
            + 2.0 * k2_D
            + 2.0 * k3_D
            + k4_D
        )

        # ----------------------------------------------------
        # 5. COMPROBAR ESTABILIDAD NUMÉRICA
        # ----------------------------------------------------

        if not (
            np.isfinite(nueva_P)
            and np.isfinite(nueva_D)
        ):
            raise ValueError(
                "La simulación produjo valores numéricos inválidos. "
                "Reduce el tiempo de simulación o aumenta la cantidad "
                "de pasos."
            )

        # Tolerar únicamente pequeños negativos atribuibles
        # al redondeo numérico.
        if nueva_P < -TOLERANCIA or nueva_D < -TOLERANCIA:
            raise ValueError(
                "La aproximación numérica produjo poblaciones negativas. "
                "Para mejorar la estabilidad, aumenta la cantidad de "
                "pasos o reduce el tiempo de simulación."
            )

        presas[i + 1] = max(nueva_P, 0.0)
        depredadores[i + 1] = max(nueva_D, 0.0)

    # --------------------------------------------------------
    # 6. VALIDAR RESULTADOS FINALES
    # --------------------------------------------------------

    if (
        not np.all(np.isfinite(presas))
        or not np.all(np.isfinite(depredadores))
    ):
        raise ValueError(
            "La simulación contiene resultados no válidos."
        )

    # --------------------------------------------------------
    # 7. DEVOLVER RESULTADOS
    # --------------------------------------------------------

    return {
        "tiempo": tiempo,

        "presas": presas,

        "depredadores": depredadores,

        "parametros": {
            "alpha": alpha,
            "beta": beta,
            "delta": delta,
            "gamma": gamma,
        },

        "iniciales": {
            "presas": presas0,
            "depredadores": depredadores0,
        },
    }


# ============================================================
# ANÁLISIS DE RESULTADOS DE LA SIMULACIÓN
# ============================================================

def analizar_simulacion(
    simulacion,
    alpha,
    beta,
    delta,
    gamma,
):
    """
    Genera observaciones sobre el comportamiento de las
    poblaciones de presas y depredadores.

    El análisis se basa en los datos numéricos obtenidos
    durante la simulación.

    Incluye:
        - Tendencia de cada población.
        - Valores máximos y mínimos.
        - Intervalos de aumento y disminución.
        - Máximos locales muestreados.
        - Umbrales de crecimiento poblacional.
    """

    if not isinstance(simulacion, dict):
        raise ValueError(
            "La simulación debe ser un diccionario de resultados."
        )

    claves = ("tiempo", "presas", "depredadores")

    if not all(clave in simulacion for clave in claves):
        raise ValueError(
            "La simulación no contiene todas las series necesarias."
        )

    parametros = _validar_parametros_modelo(
        alpha,
        beta,
        delta,
        gamma,
    )

    alpha = parametros["alpha"]
    beta = parametros["beta"]
    delta = parametros["delta"]
    gamma = parametros["gamma"]

    try:
        tiempo = np.asarray(
            simulacion["tiempo"],
            dtype=float,
        )

        presas = np.asarray(
            simulacion["presas"],
            dtype=float,
        )

        depredadores = np.asarray(
            simulacion["depredadores"],
            dtype=float,
        )

    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(
            "No fue posible interpretar los datos de la simulación."
        ) from error

    # --------------------------------------------------------
    # VALIDAR SERIES
    # --------------------------------------------------------

    if (
        tiempo.ndim != 1
        or presas.ndim != 1
        or depredadores.ndim != 1
        or len(tiempo) < 2
        or len(tiempo) != len(presas)
        or len(tiempo) != len(depredadores)
        or not np.all(np.isfinite(tiempo))
        or not np.all(np.isfinite(presas))
        or not np.all(np.isfinite(depredadores))
    ):
        raise ValueError(
            "La simulación no contiene series válidas para analizar."
        )

    if np.any(np.diff(tiempo) <= 0):
        raise ValueError(
            "Los valores de tiempo deben estar ordenados y ser crecientes."
        )

    if np.any(presas < 0) or np.any(depredadores < 0):
        raise ValueError(
            "Las poblaciones no pueden contener valores negativos."
        )

    # --------------------------------------------------------
    # RESUMEN DE CADA POBLACIÓN
    # --------------------------------------------------------

    def resumir_poblacion(nombre, valores):

        diferencia_total = valores[-1] - valores[0]

        if np.isclose(diferencia_total, 0):
            tendencia = "se mantuvo aproximadamente igual"

        elif diferencia_total > 0:
            tendencia = "aumentó"

        else:
            tendencia = "disminuyó"

        indice_maximo = int(np.argmax(valores))
        indice_minimo = int(np.argmin(valores))

        return (
            f"La población de {nombre} {tendencia} entre el inicio "
            f"({valores[0]:.4g}) y el final ({valores[-1]:.4g}). "
            f"Su máximo fue {valores[indice_maximo]:.4g} en "
            f"t={tiempo[indice_maximo]:.4g} y su mínimo fue "
            f"{valores[indice_minimo]:.4g} en "
            f"t={tiempo[indice_minimo]:.4g}."
        )

    # --------------------------------------------------------
    # RESUMEN DE CAMBIOS ENTRE PUNTOS
    # --------------------------------------------------------

    def resumir_cambios_muestreados(nombre, valores):

        cambios = np.diff(valores)

        total = len(cambios)

        aumentos = int(
            np.count_nonzero(cambios > 0)
        )

        disminuciones = int(
            np.count_nonzero(cambios < 0)
        )

        sin_cambio = total - aumentos - disminuciones

        return (
            f"Entre los puntos muestreados, la población de {nombre} "
            f"aumentó en {aumentos}/{total} intervalos, disminuyó en "
            f"{disminuciones}/{total} y no cambió en {sin_cambio}."
        )

    # --------------------------------------------------------
    # IDENTIFICACIÓN DE MÁXIMOS LOCALES
    # --------------------------------------------------------

    def resumir_maximos_locales(nombre, valores):

        indices = np.flatnonzero(
            (valores[1:-1] >= valores[:-2])
            & (valores[1:-1] > valores[2:])
        ) + 1

        if not len(indices):
            return (
                f"No se detectaron máximos locales interiores "
                f"para la población de {nombre} en los puntos muestreados."
            )

        tiempos_maximos = ", ".join(
            f"{tiempo[indice]:.4g}"
            for indice in indices[:5]
        )

        sufijo = "..." if len(indices) > 5 else ""

        return (
            f"Se detectaron {len(indices)} máximos locales muestreados "
            f"para {nombre}. Los primeros ocurren en "
            f"t={tiempos_maximos}{sufijo}."
        )

    # --------------------------------------------------------
    # GENERAR OBSERVACIONES
    # --------------------------------------------------------

    observaciones = [
        resumir_poblacion("presas", presas),
        resumir_poblacion("depredadores", depredadores),

        resumir_cambios_muestreados("presas", presas),
        resumir_cambios_muestreados("depredadores", depredadores),

        resumir_maximos_locales("presas", presas),
        resumir_maximos_locales("depredadores", depredadores),
    ]

    # --------------------------------------------------------
    # UMBRAL DE CRECIMIENTO DE DEPREDADORES
    # --------------------------------------------------------

    if delta > 0:

        umbral_presas = gamma / delta

        porcentaje_bajo = (
            100
            * np.count_nonzero(presas < umbral_presas)
            / len(presas)
        )

        porcentaje_sobre = (
            100
            * np.count_nonzero(presas > umbral_presas)
            / len(presas)
        )

        observaciones.extend([
            (
                f"El umbral de presas es γ/δ = "
                f"{umbral_presas:.4g}. En el "
                f"{porcentaje_bajo:.1f}% de los puntos muestreados, "
                "la población estuvo por debajo de ese umbral. "
                "En esa región, el modelo predice disminución de "
                "depredadores cuando su población es positiva."
            ),
            (
                f"La población de presas estuvo por encima de γ/δ "
                f"en el {porcentaje_sobre:.1f}% de los puntos "
                "muestreados. En esa región, el modelo predice "
                "crecimiento de depredadores cuando su población "
                "es positiva."
            ),
        ])

    else:

        observaciones.append(
            "Como δ=0, no existe un umbral γ/δ. "
            "La ecuación de depredadores queda "
            "dD/dt = -γD y no existe crecimiento "
            "de depredadores asociado al consumo de presas."
        )

    # --------------------------------------------------------
    # UMBRAL DE CRECIMIENTO DE PRESAS
    # --------------------------------------------------------

    if beta > 0:

        umbral_depredadores = alpha / beta

        porcentaje_bajo = (
            100
            * np.count_nonzero(
                depredadores < umbral_depredadores
            )
            / len(depredadores)
        )

        porcentaje_sobre = (
            100
            * np.count_nonzero(
                depredadores > umbral_depredadores
            )
            / len(depredadores)
        )

        observaciones.extend([
            (
                f"El umbral de depredadores es α/β = "
                f"{umbral_depredadores:.4g}. En el "
                f"{porcentaje_bajo:.1f}% de los puntos muestreados, "
                "la población de depredadores estuvo por debajo "
                "de ese umbral. El modelo predice crecimiento "
                "de presas cuando su población es positiva."
            ),
            (
                f"La población de depredadores estuvo por encima "
                f"de α/β en el {porcentaje_sobre:.1f}% de los "
                "puntos muestreados. En esa región, el modelo "
                "predice disminución de presas cuando su "
                "población es positiva."
            ),
        ])

    else:

        observaciones.append(
            "Como β=0, no existe un umbral α/β. "
            "Las presas no disminuyen por interacción "
            "con depredadores y su ecuación queda "
            "dP/dt = αP."
        )

    return observaciones


# ============================================================
# PUNTOS DE EQUILIBRIO DEL MODELO
# ============================================================

def puntos_equilibrio(
    alpha,
    beta,
    delta,
    gamma,
):
    """
    Calcula los puntos de equilibrio del sistema.

    Los puntos de equilibrio son aquellos en los que
    ambas derivadas son iguales a cero.

    Equilibrio de extinción:

        E0 = (0, 0)

    Equilibrio de coexistencia:

        E1 = (gamma/delta, alpha/beta)

    El equilibrio de coexistencia se calcula cuando
    beta y delta son mayores que cero.

    Retorna:
        Diccionario con los equilibrios.
    """

    parametros = _validar_parametros_modelo(
        alpha,
        beta,
        delta,
        gamma,
    )

    alpha = parametros["alpha"]
    beta = parametros["beta"]
    delta = parametros["delta"]
    gamma = parametros["gamma"]

    equilibrio_extincion = (0.0, 0.0)

    if beta == 0 or delta == 0:

        equilibrio_coexistencia = None

    else:

        equilibrio_coexistencia = (
            gamma / delta,
            alpha / beta,
        )

    return {
        "extincion": equilibrio_extincion,
        "coexistencia": equilibrio_coexistencia,
    }


# ============================================================
# INFORMACIÓN DESCRIPTIVA DEL MODELO
# ============================================================

def informacion_modelo():
    """
    Retorna información académica del modelo de Lotka-Volterra.

    Esta información puede utilizarse en la interfaz
    educativa de VanessaEDO.
    """

    return {
        "nombre": (
            "Modelo Depredador-Presa de Lotka-Volterra"
        ),

        "descripcion": (
            "El modelo de Lotka-Volterra es un sistema de "
            "ecuaciones diferenciales que representa la "
            "interacción entre dos poblaciones: las presas "
            "y los depredadores. Permite estudiar cómo "
            "cambian ambas poblaciones a través del tiempo."
        ),

        "objetivo": (
            "Comprender la relación entre el crecimiento "
            "de las presas y la variación de la población "
            "de depredadores mediante ecuaciones diferenciales."
        ),

        "presa": (
            "P(t) representa la población de presas "
            "en el tiempo t."
        ),

        "depredador": (
            "D(t) representa la población de depredadores "
            "en el tiempo t."
        ),

        "ecuacion_presas": (
            "dP/dt = alpha*P - beta*P*D"
        ),

        "ecuacion_depredadores": (
            "dD/dt = delta*P*D - gamma*D"
        ),

        "alpha": (
            "Tasa natural de crecimiento de las presas "
            "cuando no existen depredadores."
        ),

        "beta": (
            "Coeficiente de interacción que representa "
            "el efecto de los depredadores sobre las presas."
        ),

        "delta": (
            "Coeficiente que representa el crecimiento "
            "de los depredadores debido al consumo de presas."
        ),

        "gamma": (
            "Tasa natural de mortalidad de los depredadores."
        ),

        "metodo_numerico": (
            "Runge-Kutta de cuarto orden (RK4), utilizado "
            "para aproximar numéricamente la solución "
            "del sistema de ecuaciones diferenciales."
        ),

        "limitaciones": (
            "El modelo supone que las poblaciones interactúan "
            "en un ambiente cerrado, que las condiciones "
            "ambientales permanecen constantes y que no "
            "existen otros factores externos que modifiquen "
            "las poblaciones. Por ello, es una representación "
            "simplificada de un ecosistema real."
        ),

        "aplicaciones": (
            "Estudio de interacciones ecológicas, dinámica "
            "de poblaciones, equilibrio entre especies "
            "y comportamiento de sistemas biológicos."
        ),
    }


# ============================================================
# ANÁLISIS DE LAS ECUACIONES ESCRITAS POR EL ESTUDIANTE
# ============================================================

def _leer_lado_derecho(texto, nombre):
    """Devuelve la expresión SymPy del lado derecho de dx/dt o dy/dt."""
    import sympy as sp
    from src.core.parser import parsear_expresion, x, y

    texto = str(texto or "").strip()
    if "=" in texto:
        texto = texto.rsplit("=", 1)[1]
    if not texto.strip():
        raise ValueError(f"Escribe el lado derecho de la ecuación de {nombre}.")

    try:
        expresion = sp.expand(parsear_expresion(texto))
    except Exception as error:
        raise ValueError(
            f"No se pudo leer la ecuación de {nombre}: {str(error).rstrip('.')}. "
            "Usa * para multiplicar, por ejemplo 0.1*x - 0.02*x*y."
        ) from error

    extras = expresion.free_symbols - {x, y}
    if extras:
        nombres = ", ".join(sorted(str(s) for s in extras))
        raise ValueError(
            f"La ecuación de {nombre} contiene símbolos no permitidos ({nombres}). "
            "Escribe los parámetros con su valor numérico y usa solo x (presas) "
            "e y (depredadores)."
        )
    return expresion


def analizar_ecuaciones_lotka(texto_presas, texto_depredadores):
    """
    Analiza con SymPy un sistema escrito por el estudiante:

        dx/dt = f(x, y)      dy/dt = g(x, y)

    Comprueba que tenga la forma de Lotka-Volterra
    (f = αx − βxy, g = δxy − γy), identifica los parámetros y desarrolla
    paso a paso: factorización, equilibrios, matriz jacobiana con sus
    autovalores y la cantidad conservada.  Lanza ValueError con una
    explicación cuando la entrada no corresponde al modelo.
    """
    import sympy as sp
    from src.core.parser import x, y

    f = _leer_lado_derecho(texto_presas, "las presas (dx/dt)")
    g = _leer_lado_derecho(texto_depredadores, "los depredadores (dy/dt)")

    def coeficientes(expresion, permitidos, nombre, forma):
        try:
            polinomio = sp.Poly(expresion, x, y)
        except sp.PolynomialError:
            raise ValueError(
                f"La ecuación de {nombre} no es un polinomio en x e y. "
                f"En el modelo de Lotka-Volterra debe tener la forma {forma}."
            )
        terminos = dict(polinomio.terms())
        sobrantes = [m for m in terminos if m not in permitidos]
        if sobrantes:
            texto = ", ".join(
                sp.sstr(terminos[m] * x**m[0] * y**m[1]) for m in sobrantes
            )
            raise ValueError(
                f"La ecuación de {nombre} tiene términos que no pertenecen al "
                f"modelo: {texto}. Debe tener la forma {forma}."
            )
        return {m: sp.nsimplify(terminos.get(m, 0), rational=True)
                for m in permitidos}

    cf = coeficientes(f, [(1, 0), (1, 1)], "las presas (dx/dt)", "αx − βxy")
    cg = coeficientes(g, [(1, 1), (0, 1)], "los depredadores (dy/dt)", "δxy − γy")

    alpha, beta = cf[(1, 0)], -cf[(1, 1)]
    delta, gamma = cg[(1, 1)], -cg[(0, 1)]

    problemas = []
    for simbolo, valor, termino in (
        ("α", alpha, "el término en x de dx/dt debe ser positivo (+αx)"),
        ("β", beta, "el término en xy de dx/dt debe ser negativo (−βxy)"),
        ("δ", delta, "el término en xy de dy/dt debe ser positivo (+δxy)"),
        ("γ", gamma, "el término en y de dy/dt debe ser negativo (−γy)"),
    ):
        if not valor.is_positive:
            problemas.append(f"{simbolo} = {sp.sstr(valor)}: {termino}.")
    if problemas:
        raise ValueError(
            "Las ecuaciones no tienen los signos del modelo Lotka-Volterra. "
            + " ".join(problemas)
        )

    a, b, d, c = sp.symbols("alpha beta delta gamma", positive=True)
    pasos = []

    pasos.append({
        "titulo": "Sistema ingresado",
        "texto": "Estas son las dos ecuaciones que escribiste, interpretadas "
                 "por SymPy. x es la población de presas e y la de depredadores.",
        "latex": [r"\frac{dx}{dt} = " + sp.latex(f),
                  r"\frac{dy}{dt} = " + sp.latex(g)],
    })

    pasos.append({
        "titulo": "Identificación de los parámetros",
        "texto": "Se comparan término a término con la forma general del modelo. "
                 "El coeficiente de x da α, el de xy en la primera ecuación da −β, "
                 "el de xy en la segunda da δ y el de y da −γ.",
        "latex": [r"\frac{dx}{dt} = \alpha x - \beta x y \quad\Rightarrow\quad "
                  rf"\alpha = {sp.latex(alpha)},\ \ \beta = {sp.latex(beta)}",
                  r"\frac{dy}{dt} = \delta x y - \gamma y \quad\Rightarrow\quad "
                  rf"\delta = {sp.latex(delta)},\ \ \gamma = {sp.latex(gamma)}"],
    })

    pasos.append({
        "titulo": "Factorización",
        "texto": "Se saca factor común. Así se ve cuándo crece cada población: "
                 f"las presas crecen si y < α/β = {sp.latex(alpha / beta)} y los "
                 f"depredadores crecen si x > γ/δ = {sp.latex(gamma / delta)}.",
        "latex": [r"\frac{dx}{dt} = " + sp.latex(sp.factor(f)),
                  r"\frac{dy}{dt} = " + sp.latex(sp.factor(g))],
    })

    soluciones = sp.solve([f, g], [x, y], dict=True)
    equilibrios = sorted(
        [(sp.nsimplify(s[x], rational=True), sp.nsimplify(s[y], rational=True))
         for s in soluciones],
        key=lambda p: (float(p[0]), float(p[1])),
    )
    pasos.append({
        "titulo": "Puntos de equilibrio",
        "texto": "Se igualan las dos ecuaciones a cero y SymPy resuelve el "
                 "sistema. En un equilibrio ninguna población cambia.",
        "latex": [sp.latex(f) + " = 0,\\qquad " + sp.latex(g) + " = 0"]
                 + [rf"(x^*, y^*) = \left({sp.latex(p[0])},\ {sp.latex(p[1])}\right)"
                    for p in equilibrios],
    })

    jacobiana = sp.Matrix([[f.diff(x), f.diff(y)], [g.diff(x), g.diff(y)]])
    pasos.append({
        "titulo": "Matriz jacobiana",
        "texto": "Contiene las derivadas parciales de cada ecuación. Evaluada en "
                 "un equilibrio indica qué ocurre con las poblaciones cerca de él.",
        "latex": [r"J(x, y) = \begin{pmatrix} \partial f/\partial x & "
                  r"\partial f/\partial y \\ \partial g/\partial x & "
                  r"\partial g/\partial y \end{pmatrix} = " + sp.latex(jacobiana)],
    })

    clasificacion = []
    latex_equilibrios = []
    for punto in equilibrios:
        j_punto = jacobiana.subs({x: punto[0], y: punto[1]})
        autovalores = list(j_punto.eigenvals().keys())
        if all(sp.re(v) == 0 and sp.im(v) != 0 for v in autovalores):
            tipo = ("centro: los autovalores son imaginarios puros, así que "
                    "las poblaciones giran alrededor de este punto en ciclos")
        elif any(sp.re(v) > 0 for v in autovalores) and any(sp.re(v) < 0 for v in autovalores):
            tipo = ("punto de silla (inestable): un autovalor es positivo y otro "
                    "negativo, así que las poblaciones se alejan de este punto")
        else:
            tipo = "equilibrio con autovalores " + ", ".join(sp.sstr(v) for v in autovalores)
        clasificacion.append((punto, autovalores, tipo))
        latex_equilibrios.append(
            rf"J\left({sp.latex(punto[0])}, {sp.latex(punto[1])}\right) = "
            + sp.latex(j_punto) + r",\quad \lambda = "
            + ",\\ ".join(sp.latex(v) for v in autovalores)
        )
    pasos.append({
        "titulo": "Estabilidad de cada equilibrio",
        "texto": " ".join(
            f"En ({sp.sstr(p[0])}, {sp.sstr(p[1])}) es un {t}." for p, _, t in clasificacion
        ),
        "latex": latex_equilibrios,
    })

    V = delta * x - gamma * sp.log(x) + beta * y - alpha * sp.log(y)
    derivada_V = sp.simplify(V.diff(x) * f + V.diff(y) * g)
    pasos.append({
        "titulo": "Cantidad conservada",
        "texto": "La función V(x, y) no cambia a lo largo de una trayectoria: "
                 "SymPy verifica que su derivada respecto del tiempo es "
                 f"{sp.sstr(derivada_V)}. Por eso las órbitas del diagrama de fase "
                 "son curvas cerradas.",
        "latex": [r"V(x, y) = " + sp.latex(V),
                  r"\frac{dV}{dt} = \frac{\partial V}{\partial x}\frac{dx}{dt} + "
                  r"\frac{\partial V}{\partial y}\frac{dy}{dt} = "
                  + sp.latex(derivada_V)],
    })

    return {
        "f": f,
        "g": g,
        "parametros": {"alpha": float(alpha), "beta": float(beta),
                       "delta": float(delta), "gamma": float(gamma)},
        "parametros_exactos": {"alpha": alpha, "beta": beta,
                               "delta": delta, "gamma": gamma},
        "equilibrios": equilibrios,
        "jacobiana": jacobiana,
        "clasificacion": clasificacion,
        "cantidad_conservada": V,
        "derivada_conservada": derivada_V,
        "pasos": pasos,
    }
