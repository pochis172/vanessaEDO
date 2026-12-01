"""
Interfaz del modelo depredador-presa de Lotka-Volterra.

La lógica matemática (sistema, RK4, equilibrios y análisis) está en
src/modelos/lotka_volterra.py.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import sympy as sp
from PIL import Image

from src.core.parser import parsear_expresion
from src.modelos.lotka_volterra import (
    analizar_ecuaciones_lotka,
    analizar_simulacion,
    informacion_modelo,
    puntos_equilibrio,
    simular_lotka_volterra,
)
from src.ui.graficas import (
    crear_grafica_comparacion_lotka,
    crear_grafica_lotka_volterra,
    crear_plano_fase_lotka,
)


# ============================================================
# LÓGICA: EQUILIBRIOS CON SYMPY
# ============================================================

def equilibrios_simbolicos():
    """
    Resuelve con SymPy el sistema dP/dt = 0, dD/dt = 0 en forma
    simbólica y devuelve las ecuaciones y sus soluciones.
    """
    P, D = sp.symbols("x y", nonnegative=True)
    alpha, beta, delta, gamma = sp.symbols(
        "alpha beta delta gamma", positive=True
    )

    ecuacion_presas = sp.Eq(alpha * P - beta * P * D, 0)
    ecuacion_depredadores = sp.Eq(delta * P * D - gamma * D, 0)

    soluciones = sp.solve(
        [ecuacion_presas, ecuacion_depredadores], [P, D], dict=True
    )

    return {
        "ecuaciones": (ecuacion_presas, ecuacion_depredadores),
        "soluciones": sorted(
            [(s[P], s[D]) for s in soluciones],
            key=lambda par: sp.default_sort_key(par),
        ),
        "simbolos": (P, D),
    }


def ejemplo_numerico(alpha=0.10, beta=0.02, delta=0.01, gamma=0.10,
                     presas0=40.0, depredadores0=9.0, h=0.1):
    """
    Calcula, paso a paso, el ejemplo numérico del módulo: tasas de cambio
    iniciales, equilibrio y un paso de Euler y de Runge-Kutta 4.
    """
    def campo(u):
        presas, depredadores = u
        return np.array([
            alpha * presas - beta * presas * depredadores,
            delta * presas * depredadores - gamma * depredadores,
        ])

    u0 = np.array([presas0, depredadores0])
    k1 = campo(u0)
    k2 = campo(u0 + h / 2 * k1)
    k3 = campo(u0 + h / 2 * k2)
    k4 = campo(u0 + h * k3)

    return {
        "parametros": (alpha, beta, delta, gamma),
        "u0": u0,
        "h": h,
        "nacimientos": alpha * presas0,
        "depredacion": beta * presas0 * depredadores0,
        "alimentacion": delta * presas0 * depredadores0,
        "muertes": gamma * depredadores0,
        "dP": k1[0],
        "dD": k1[1],
        "equilibrio": (gamma / delta, alpha / beta),
        "k": (k1, k2, k3, k4),
        "euler": u0 + h * k1,
        "rk4": u0 + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4),
    }


def casos_extremos():
    """
    Resuelve con SymPy los dos casos en que una especie falta:
    sin depredadores (dP/dt = αP) y sin presas (dD/dt = −γD).
    """
    t = sp.Symbol("t", nonnegative=True)
    alpha, gamma = sp.symbols("alpha gamma", positive=True)
    P0, D0 = sp.symbols("x_0 y_0", positive=True)
    P = sp.Function("x")
    D = sp.Function("y")

    sin_depredadores = sp.dsolve(
        sp.Eq(P(t).diff(t), alpha * P(t)), P(t), ics={P(0): P0}
    )
    sin_presas = sp.dsolve(
        sp.Eq(D(t).diff(t), -gamma * D(t)), D(t), ics={D(0): D0}
    )
    return sin_depredadores, sin_presas


def validar_parametros(alpha, beta, delta, gamma, presas0, depredadores0,
                       tiempo_final, pasos):
    """Devuelve la lista de problemas encontrados en los datos de entrada."""
    errores = []

    for nombre, valor in (("α", alpha), ("β", beta), ("δ", delta), ("γ", gamma)):
        if not np.isfinite(valor) or valor <= 0:
            errores.append(
                f"{nombre} debe ser un número positivo (ahora vale {valor:g}): "
                "con un valor cero o negativo el modelo pierde su sentido "
                "biológico."
            )

    for nombre, valor in (("Las presas iniciales", presas0),
                          ("Los depredadores iniciales", depredadores0)):
        if not np.isfinite(valor) or valor <= 0:
            errores.append(
                f"{nombre} deben ser mayores que cero: si una especie empieza "
                "en 0 no hay interacción que simular."
            )

    if not np.isfinite(tiempo_final) or tiempo_final <= 0:
        errores.append("El tiempo de simulación debe ser mayor que cero.")

    if pasos < 100:
        errores.append("Se necesitan al menos 100 puntos de cálculo.")

    if not errores and tiempo_final / pasos > 0.5:
        errores.append(
            f"El paso de tiempo h = {tiempo_final / pasos:.3g} es demasiado "
            "grande: aumenta los puntos de cálculo o reduce el tiempo."
        )

    return errores


def _extremos_locales(tiempo, valores):
    """Tiempos y valores de los máximos y mínimos locales de una serie."""
    v = np.asarray(valores, dtype=float)
    t = np.asarray(tiempo, dtype=float)
    centro = v[1:-1]
    maximos = (centro > v[:-2]) & (centro >= v[2:])
    minimos = (centro < v[:-2]) & (centro <= v[2:])
    return (
        list(zip(t[1:-1][maximos], centro[maximos])),
        list(zip(t[1:-1][minimos], centro[minimos])),
    )


def _f(valor):
    return f"{float(valor):.4g}"


def interpretar_simulacion(simulacion):
    """
    Construye, a partir de los datos reales de la simulación, la
    explicación de cada gráfica, de la tabla y el análisis de resultados.
    """
    t = np.asarray(simulacion["tiempo"], dtype=float)
    x = np.asarray(simulacion["presas"], dtype=float)
    y = np.asarray(simulacion["depredadores"], dtype=float)
    p = simulacion["parametros"]
    alpha, beta, delta, gamma = p["alpha"], p["beta"], p["delta"], p["gamma"]
    x_eq, y_eq = gamma / delta, alpha / beta
    T = t[-1]

    max_x, min_x = _extremos_locales(t, x)
    max_y, min_y = _extremos_locales(t, y)
    periodo = _estimar_periodo(t, x)

    nac, dep = alpha * x[0], beta * x[0] * y[0]
    ali, mue = delta * x[0] * y[0], gamma * y[0]
    dx0, dy0 = nac - dep, ali - mue

    i_max_x, i_min_x = int(np.argmax(x)), int(np.argmin(x))
    i_max_y, i_min_y = int(np.argmax(y)), int(np.argmin(y))

    retraso = None
    if max_x:
        t_pico_x = max_x[0][0]
        posteriores = [tm for tm, _ in max_y if tm > t_pico_x]
        if posteriores:
            retraso = posteriores[0] - t_pico_x

    def tendencia(valor):
        if abs(valor) < 1e-12:
            return "se mantiene constante"
        return "aumenta" if valor > 0 else "disminuye"

    # ---------------- Gráfica de presas ----------------
    presas = [
        f"Eje horizontal: el tiempo t, de 0 a {_f(T)}. Eje vertical: el "
        "número de presas x(t).",
        f"La población empieza en {_f(x[0])} presas. En ese instante nacen "
        f"αx = {_f(nac)} por unidad de tiempo y se pierden βxy = {_f(dep)} "
        f"por depredación, así que al inicio la población {tendencia(dx0)} "
        f"(dx/dt = {_f(dx0)}).",
        f"El valor más alto es {_f(x[i_max_x])} presas (t ≈ {_f(t[i_max_x])}), "
        f"cuando había {_f(y[i_max_x])} depredadores; el más bajo es "
        f"{_f(x[i_min_x])} (t ≈ {_f(t[i_min_x])}), cuando había "
        f"{_f(y[i_min_x])} depredadores.",
        f"La población oscila alrededor del equilibrio x* = γ/δ = {_f(x_eq)} "
        f"(línea discontinua): pasa el {100 * np.mean(x > x_eq):.0f} % del "
        "tiempo por encima de ese valor.",
        "Interpretación biológica: cuando hay pocos depredadores las presas "
        "se reproducen más rápido de lo que son cazadas y crecen; cuando los "
        "depredadores abundan, la depredación supera a los nacimientos y las "
        "presas disminuyen.",
    ]
    if len(max_x) >= 2:
        presas.append(
            f"Se observan {len(max_x)} máximos; entre uno y otro pasan unas "
            f"{_f(periodo)} unidades de tiempo (el período del ciclo)."
        )
    elif not max_x:
        presas.append(
            "En el tiempo simulado no se completa ningún ciclo: aumenta el "
            "tiempo de simulación para observar las oscilaciones."
        )

    # ---------------- Gráfica de depredadores ----------------
    depredadores = [
        f"Eje horizontal: el tiempo t. Eje vertical: el número de "
        "depredadores y(t).",
        f"Empieza en {_f(y[0])} depredadores. Por el alimento nacen "
        f"δxy = {_f(ali)} y mueren γy = {_f(mue)} por unidad de tiempo, así "
        f"que al inicio la población {tendencia(dy0)} (dy/dt = {_f(dy0)}).",
        f"El máximo es {_f(y[i_max_y])} depredadores (t ≈ {_f(t[i_max_y])}), "
        f"cuando quedaban {_f(x[i_max_y])} presas; el mínimo es "
        f"{_f(y[i_min_y])} (t ≈ {_f(t[i_min_y])}).",
        f"Oscila alrededor del equilibrio y* = α/β = {_f(y_eq)}: los "
        "depredadores crecen cuando hay más presas que x* y disminuyen "
        "cuando hay menos.",
        "Interpretación biológica: la abundancia de alimento permite que "
        "los depredadores se reproduzcan; cuando lo han consumido, escasea "
        "la comida y su población cae por mortalidad natural.",
    ]

    # ---------------- Gráfica comparativa ----------------
    comparativa = [
        "Eje horizontal: el tiempo t. Eje vertical: el número de individuos "
        "de cada especie (presas y depredadores en la misma escala).",
        "Las dos curvas suben y bajan de forma alternada: es el ciclo "
        "depredador-presa.",
    ]
    if retraso is not None:
        comparativa.append(
            f"El pico de depredadores llega unas {_f(retraso)} unidades de "
            "tiempo después del pico de presas: primero tiene que haber "
            "alimento para que los depredadores se reproduzcan."
        )
    if periodo:
        comparativa.append(
            f"Cada ciclo dura unas {_f(periodo)} unidades de tiempo; en la "
            f"simulación se ven unos {T / periodo:.1f} ciclos."
        )
    comparativa.append(
        "Cuando las presas están en su punto más bajo, los depredadores "
        "empiezan a disminuir; eso permite que las presas se recuperen y "
        "el ciclo vuelve a empezar."
    )

    # ---------------- Diagrama de fase ----------------
    area = 0.5 * np.sum(x[:-1] * y[1:] - x[1:] * y[:-1])
    sentido = "contrario a las agujas del reloj" if area > 0 else "de las agujas del reloj"
    tamano = max(np.ptp(x), np.ptp(y), 1e-12)
    # La órbita se cierra si, más adelante, la trayectoria vuelve a pasar
    # cerca del punto inicial.
    distancias = np.hypot(x - x[0], y - y[0]) / tamano
    alejada = np.argmax(distancias > 0.2) if np.any(distancias > 0.2) else len(x)
    cerrada = bool(np.any(distancias[alejada:] < 0.05))
    fase = [
        "Eje horizontal: número de presas x. Eje vertical: número de "
        "depredadores y. El tiempo no aparece en los ejes: avanza a lo largo "
        "de la curva.",
        f"La curva empieza en ({_f(x[0])}, {_f(y[0])}) (círculo) y gira en "
        f"sentido {sentido} alrededor del equilibrio "
        f"({_f(x_eq)}, {_f(y_eq)}) (estrella).",
        f"Las presas recorren desde {_f(x.min())} hasta {_f(x.max())} y los "
        f"depredadores desde {_f(y.min())} hasta {_f(y.max())}.",
        "La curva es cerrada: el sistema vuelve una y otra vez al mismo "
        "estado y repite el ciclo sin acercarse ni alejarse del equilibrio."
        if cerrada else
        "En el tiempo simulado la curva todavía no se cierra; con más tiempo "
        "se completaría la órbita.",
        "Lectura de la curva: a la derecha (muchas presas) los depredadores "
        "suben; arriba (muchos depredadores) las presas bajan; a la izquierda "
        "los depredadores bajan; abajo las presas se recuperan.",
    ]

    # ---------------- Tabla ----------------
    tabla = [
        f"La tabla tiene {len(t)} filas, una por instante calculado; el paso "
        f"entre filas es h ≈ {_f(t[1] - t[0])}.",
        f"Primera fila (t = 0): {_f(x[0])} presas y {_f(y[0])} depredadores. "
        f"Última fila (t = {_f(T)}): {_f(x[-1])} presas y {_f(y[-1])} "
        "depredadores.",
        "Cada fila corresponde a un punto de las gráficas: los máximos y "
        "mínimos descritos arriba son los valores más altos y más bajos de "
        "cada columna.",
    ]

    # ---------------- Análisis ----------------
    conclusiones = [
        f"Con α = {alpha:g}, β = {beta:g}, δ = {delta:g} y γ = {gamma:g}, el "
        f"equilibrio de coexistencia es ({_f(x_eq)}, {_f(y_eq)}).",
        f"Las condiciones iniciales ({_f(x[0])}, {_f(y[0])}) están "
        + ("lejos del equilibrio, por eso las oscilaciones son amplias."
           if abs(x[0] - x_eq) / x_eq > 0.5 or abs(y[0] - y_eq) / y_eq > 0.5
           else "cerca del equilibrio, por eso las oscilaciones son pequeñas."),
        "Ninguna especie se extingue en la simulación: ambas poblaciones se "
        "mantienen positivas y oscilan."
        if x.min() > 0 and y.min() > 0 else
        "Alguna población llega a valores muy cercanos a cero.",
        f"El período teórico cerca del equilibrio es 2π/√(αγ) = "
        f"{_f(2 * np.pi / np.sqrt(alpha * gamma))}"
        + (f"; en esta simulación es {_f(periodo)} porque las órbitas "
           "grandes tardan más." if periodo else "."),
    ]

    return {
        "presas": presas,
        "depredadores": depredadores,
        "comparativa": comparativa,
        "fase": fase,
        "tabla": tabla,
        "conclusiones": conclusiones,
        "periodo": periodo,
        "retraso": retraso,
        "equilibrio": (x_eq, y_eq),
    }


# ============================================================
# GRÁFICAS
# ============================================================

def _figura_serie(tiempo, valores, titulo, etiqueta, color, equilibrio=None):
    figura, eje = plt.subplots(figsize=(10, 4))
    eje.plot(tiempo, valores, color=color, linewidth=2.2, label=etiqueta)

    if equilibrio is not None:
        eje.axhline(
            equilibrio,
            color="#6B7280",
            linestyle="--",
            linewidth=1.2,
            label=f"Equilibrio = {equilibrio:.4g}",
        )

    eje.set_title(titulo)
    eje.set_xlabel("Tiempo t")
    eje.set_ylabel("Individuos")
    eje.grid(True, alpha=0.3)
    eje.legend()
    figura.tight_layout()
    return figura


def _mostrar_figura(figura, explicacion):
    st.pyplot(figura, width="stretch")
    plt.close(figura)
    st.caption(explicacion)


# ============================================================
# SECCIONES DE TEORÍA
# ============================================================

def _seccion_que_es(informacion):
    st.header("A. ¿Qué es el modelo Lotka-Volterra?")

    st.subheader("¿Qué significa «Lotka-Volterra»?")

    st.write(
        "El nombre viene de los dos científicos que propusieron el modelo, "
        "cada uno por su cuenta y casi al mismo tiempo:"
    )

    col_lotka, col_volterra = st.columns(2)

    with col_lotka:
        with st.container(border=True):
            st.markdown("**Alfred J. Lotka (1880–1949)**")
            st.write(
                "Químico y matemático estadounidense. En 1925 publicó las "
                "ecuaciones para estudiar reacciones químicas y poblaciones "
                "de seres vivos."
            )

    with col_volterra:
        with st.container(border=True):
            st.markdown("**Vito Volterra (1860–1940)**")
            st.write(
                "Matemático italiano. En 1926 llegó a las mismas ecuaciones "
                "para explicar por qué, al pescar menos en el mar Adriático "
                "durante la Primera Guerra Mundial, aumentó la proporción de "
                "peces depredadores."
            )

    st.write(
        "Por eso el modelo lleva los dos apellidos. También se le llama "
        "**modelo depredador-presa**, porque describe la relación entre una "
        "especie que caza (el depredador) y otra que es cazada (la presa)."
    )

    ruta_imagen = (
        Path(__file__).resolve().parents[1]
        / "modelos"
        / "depredador_presa.png"
    )

    if ruta_imagen.exists():
        _, col_centro, _ = st.columns([1, 3, 1])
        with col_centro:
            st.image(
                Image.open(ruta_imagen).convert("RGB"),
                caption="Interacción entre depredadores y presas",
                width="stretch",
            )
    else:
        st.warning(
            "No se encontró la imagen depredador_presa.png "
            "en la carpeta src/modelos."
        )

    st.subheader("¿Qué describe el modelo?")

    st.write(
        "Es un **sistema de dos ecuaciones diferenciales** que describe cómo "
        "cambian con el tiempo dos poblaciones que dependen una de la otra: "
        "las **presas** (por ejemplo, conejos) y los **depredadores** (por "
        "ejemplo, zorros). Una ecuación indica cómo cambia el número de "
        "presas y la otra cómo cambia el número de depredadores."
    )

    st.markdown("**Las cuatro ideas del modelo, en palabras sencillas:**")

    col1, col2 = st.columns(2)
    ideas = [
        ("Las presas se reproducen",
         "Si no hubiera depredadores, los conejos aumentarían sin parar."),
        ("Los depredadores cazan presas",
         "Cada encuentro entre un zorro y un conejo puede quitar un conejo."),
        ("Los depredadores se alimentan",
         "Cuantas más presas comen, más zorros nacen."),
        ("Los depredadores mueren sin alimento",
         "Si no hubiera conejos, los zorros irían desapareciendo."),
    ]
    for indice, (titulo, texto) in enumerate(ideas):
        with (col1 if indice % 2 == 0 else col2):
            with st.container(border=True):
                st.markdown(f"**{indice + 1}. {titulo}**")
                st.write(texto)

    st.info(f"**Objetivo:** {informacion['objetivo']}")

    st.markdown("**¿Dónde se aplica?**")
    st.markdown(
        "- **Ecología:** linces y liebres en Canadá, lobos y alces, peces en "
        "lagos y mares.\n"
        "- **Pesca y conservación:** decidir cuánto se puede pescar sin "
        "dañar el equilibrio de las especies.\n"
        "- **Agricultura:** control de plagas con insectos depredadores.\n"
        "- **Medicina:** interacción entre virus y células del sistema "
        "inmune.\n"
        "- **Economía:** competencia entre empresas o entre empleo y "
        "salarios (modelo de Goodwin)."
    )


def _seccion_ejemplos():
    st.subheader("Ejemplos resueltos paso a paso")

    d = _ejemplo_numerico_cache()
    alpha, beta, delta, gamma = d["parametros"]
    presas0, depredadores0 = d["u0"]

    st.markdown("#### Ejemplo 1. ¿Qué pasa en el primer instante?")

    st.markdown("**Paso 1. Datos del problema**")
    st.write(
        f"Un ecosistema tiene {presas0:g} conejos y {depredadores0:g} zorros. "
        f"Los parámetros son α = {alpha:g}, β = {beta:g}, δ = {delta:g} y "
        f"γ = {gamma:g}."
    )

    st.markdown("**Paso 2. Cambio de las presas: se sustituye en la primera ecuación**")
    st.latex(
        r"\frac{dx}{dt}=\alpha x-\beta xy="
        rf"({alpha:g})({presas0:g})-({beta:g})({presas0:g})({depredadores0:g})"
        rf"={d['nacimientos']:g}-{d['depredacion']:g}={d['dP']:g}"
    )
    st.write(
        f"Nacen {d['nacimientos']:g} conejos por unidad de tiempo, pero los "
        f"zorros cazan {d['depredacion']:g}. Como el resultado es negativo, "
        "**las presas empiezan a disminuir**."
    )

    st.markdown("**Paso 3. Cambio de los depredadores: se sustituye en la segunda ecuación**")
    st.latex(
        r"\frac{dy}{dt}=\delta xy-\gamma y="
        rf"({delta:g})({presas0:g})({depredadores0:g})-({gamma:g})({depredadores0:g})"
        rf"={d['alimentacion']:g}-{d['muertes']:g}={d['dD']:g}"
    )
    st.write(
        f"Gracias al alimento nacen {d['alimentacion']:g} zorros y mueren "
        f"{d['muertes']:g}. El resultado es positivo: **los depredadores "
        "empiezan a aumentar**."
    )

    st.markdown("**Paso 4. Punto de equilibrio**")
    st.latex(
        rf"x^*=\frac{{\gamma}}{{\delta}}=\frac{{{gamma:g}}}{{{delta:g}}}"
        rf"={d['equilibrio'][0]:g},\qquad "
        rf"y^*=\frac{{\alpha}}{{\beta}}=\frac{{{alpha:g}}}{{{beta:g}}}"
        rf"={d['equilibrio'][1]:g}"
    )
    st.write(
        f"Con {d['equilibrio'][0]:g} conejos y {d['equilibrio'][1]:g} zorros "
        f"las poblaciones no cambiarían. Como hay {presas0:g} conejos (muchos "
        "más que en el equilibrio), sobra alimento y los zorros crecen."
    )

    st.markdown(f"**Paso 5. Avanzar un paso de tiempo (h = {d['h']:g}) con Runge-Kutta 4**")
    nombres = ["k_1", "k_2", "k_3", "k_4"]
    for nombre, k in zip(nombres, d["k"]):
        st.latex(rf"{nombre}=({k[0]:.4f},\;{k[1]:.4f})")
    st.latex(
        r"u_1=u_0+\frac{h}{6}(k_1+2k_2+2k_3+k_4)="
        rf"({d['rk4'][0]:.4f},\;{d['rk4'][1]:.4f})"
    )
    st.write(
        f"Después de {d['h']:g} unidades de tiempo hay unos "
        f"{d['rk4'][0]:.2f} conejos y {d['rk4'][1]:.2f} zorros. Con el método "
        f"de Euler, más simple, se obtendría ({d['euler'][0]:.2f}, "
        f"{d['euler'][1]:.2f}); RK4 es más preciso porque promedia cuatro "
        "pendientes."
    )

    st.markdown("**Paso 6. Interpretación**")
    st.write(
        "Repitiendo este paso miles de veces se obtiene toda la evolución: "
        "los conejos bajan, luego bajan los zorros por falta de alimento, "
        "después los conejos se recuperan y el ciclo se repite. Es lo que "
        "calcula la simulación de la sección C."
    )

    st.markdown("#### Ejemplo 2. ¿Qué pasa si falta una de las especies?")

    sin_depredadores, sin_presas = _casos_extremos_cache()

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("**Sin depredadores (y = 0)**")
            st.write("La primera ecuación queda:")
            st.latex(r"\frac{dx}{dt}=\alpha x")
            st.write("SymPy la resuelve:")
            st.latex(sp.latex(sin_depredadores))
            st.write(
                "Las presas crecen sin límite (crecimiento exponencial)."
            )

    with col2:
        with st.container(border=True):
            st.markdown("**Sin presas (x = 0)**")
            st.write("La segunda ecuación queda:")
            st.latex(r"\frac{dy}{dt}=-\gamma y")
            st.write("SymPy la resuelve:")
            st.latex(sp.latex(sin_presas))
            st.write(
                "Los depredadores disminuyen hasta desaparecer."
            )

    st.info(
        "Conclusión: cada especie necesita a la otra para que exista el "
        "ciclo. Solo cuando conviven aparecen las oscilaciones."
    )


def _seccion_formulacion(informacion):
    st.header("B. Formulación matemática")

    st.write(
        "El modelo se escribe como un sistema de dos ecuaciones "
        "diferenciales de primer orden, una para cada población:"
    )

    st.latex(r"\frac{dx}{dt}=\alpha x-\beta xy")
    st.latex(r"\frac{dy}{dt}=\delta xy-\gamma y")

    st.caption(
        "En algunos textos el mismo sistema se escribe con P (presas) y D "
        "(depredadores): dP/dt = αP − βPD,  dD/dt = δPD − γD."
    )

    st.markdown("**Variables y parámetros**")
    st.table({
        "Símbolo": ["t", "x(t)", "y(t)", "α", "β", "δ", "γ"],
        "Nombre": [
            "Tiempo",
            "Población de presas",
            "Población de depredadores",
            "Tasa de crecimiento de las presas",
            "Tasa de depredación",
            "Tasa de crecimiento de los depredadores",
            "Tasa de mortalidad de los depredadores",
        ],
        "Significado": [
            "Variable independiente.",
            "Número de presas en el instante t.",
            "Número de depredadores en el instante t.",
            informacion["alpha"],
            informacion["beta"],
            informacion["delta"],
            informacion["gamma"],
        ],
    })

    st.markdown("**Significado de cada término**")

    col_presas, col_depredadores = st.columns(2)

    with col_presas:
        with st.container(border=True):
            st.markdown("**Ecuación de las presas**")
            st.latex(r"\underbrace{\alpha x}_{\text{nacimientos}}"
                     r"\;-\;\underbrace{\beta xy}_{\text{depredación}}")
            st.write(
                "αx: las presas se reproducen en proporción a cuántas hay. "
                "βxy: el producto x·y mide los encuentros entre especies; "
                "cada encuentro puede terminar con una presa comida."
            )

    with col_depredadores:
        with st.container(border=True):
            st.markdown("**Ecuación de los depredadores**")
            st.latex(r"\underbrace{\delta xy}_{\text{alimentación}}"
                     r"\;-\;\underbrace{\gamma y}_{\text{muertes}}")
            st.write(
                "δxy: los depredadores se reproducen gracias a las presas "
                "que comen. γy: sin alimento mueren de forma natural."
            )

    st.write(
        "Las dos ecuaciones están **acopladas**: el término xy aparece en "
        "ambas, así que lo que pasa con una población cambia a la otra. Es "
        "un sistema **no lineal** (por el producto xy) y **autónomo** (t no "
        "aparece de forma explícita)."
    )


def _seccion_funcionamiento():
    st.subheader("¿Cómo funciona el modelo?")

    col_pasos, col_ciclo = st.columns(2, gap="large")

    with col_pasos:
        st.markdown("**Procedimiento del programa**")
        st.markdown(
            "1. Definir las poblaciones x(t) e y(t).\n"
            "2. Definir los parámetros α, β, δ, γ.\n"
            "3. Plantear el sistema de ecuaciones diferenciales.\n"
            "4. Fijar las condiciones iniciales P(0) y D(0).\n"
            "5. Calcular los equilibrios con SymPy.\n"
            "6. Simular el sistema con Runge-Kutta de cuarto orden (RK4).\n"
            "7. Generar los datos numéricos con NumPy.\n"
            "8. Construir la tabla y las gráficas.\n"
            "9. Interpretar el comportamiento de las poblaciones."
        )

    with col_ciclo:
        st.markdown("**El ciclo depredador-presa**")
        st.markdown(
            "1. **Hay pocas presas y pocos depredadores:** las presas crecen.\n"
            "2. **Hay muchas presas:** los depredadores tienen alimento y "
            "crecen.\n"
            "3. **Hay muchos depredadores:** comen más presas de las que "
            "nacen y las presas disminuyen.\n"
            "4. **Hay pocas presas:** los depredadores se quedan sin "
            "alimento y disminuyen. El ciclo vuelve a empezar."
        )

    st.markdown("**¿Por qué se resuelve numéricamente?**")
    st.write(
        "El sistema no tiene una solución x(t), y(t) que se pueda escribir "
        "con funciones elementales. Por eso el programa usa SymPy para la "
        "parte exacta (los equilibrios) y aproxima las trayectorias con el "
        "método de Runge-Kutta de cuarto orden:"
    )
    st.latex(
        r"u_{n+1}=u_n+\frac{h}{6}\left(k_1+2k_2+2k_3+k_4\right)"
    )
    st.caption(
        "u = (x, y) es el estado del sistema, h el paso de tiempo y k₁…k₄ "
        "las pendientes evaluadas al inicio, en dos puntos intermedios y al "
        "final de cada paso."
    )


def _seccion_equilibrios():
    st.subheader("Puntos de equilibrio (calculados con SymPy)")

    st.write(
        "Un equilibrio es un estado en el que ninguna población cambia: "
        "ambas derivadas son cero. SymPy resuelve el sistema de forma "
        "simbólica, es decir, para cualquier valor de los parámetros:"
    )

    datos = _equilibrios_simbolicos_cache()

    for ecuacion in datos["ecuaciones"]:
        st.latex(sp.latex(ecuacion))

    st.code(
        "sp.solve([alpha*P - beta*P*D, delta*P*D - gamma*D], [P, D])",
        language="python",
    )

    P, D = datos["simbolos"]

    for presas, depredadores in datos["soluciones"]:
        st.latex(
            r"(x^*,y^*)=\left(" + sp.latex(presas) + ",\\;"
            + sp.latex(depredadores) + r"\right)"
        )

    st.markdown(
        "- **(0, 0):** extinción de ambas especies. Es inestable: si "
        "aparecen unas pocas presas, crecen.\n"
        "- **(γ/δ, α/β):** coexistencia. Tiene sentido biológico cuando "
        "α, β, γ, δ > 0. Las trayectorias giran alrededor de este punto "
        "formando ciclos cerrados.\n"
        "- Observa que el equilibrio de **presas** depende de los parámetros "
        "de los **depredadores** (γ, δ) y viceversa."
    )


# ============================================================
# SIMULACIÓN
# ============================================================

EJEMPLOS_ECUACIONES = {
    "Modelo base (equilibrio en 10 presas y 5 depredadores)":
        ("0.1*x - 0.02*x*y", "0.01*x*y - 0.1*y", 40.0, 9.0, 200.0),
    "Ciclo rápido (presas que se reproducen mucho)":
        ("0.5*x - 0.01*x*y", "0.005*x*y - 0.3*y", 40.0, 9.0, 60.0),
    "Depredadores de vida larga (γ pequeño)":
        ("0.2*x - 0.04*x*y", "0.02*x*y - 0.05*y", 10.0, 3.0, 300.0),
}


def _cargar_ejemplo_ecuaciones():
    nombre = st.session_state.get("lotka_ec_ejemplo")
    if nombre in EJEMPLOS_ECUACIONES:
        presas, depredadores, x0, y0, tiempo = EJEMPLOS_ECUACIONES[nombre]
        st.session_state["lotka_ec_presas"] = presas
        st.session_state["lotka_ec_depredadores"] = depredadores
        st.session_state["lotka_ec_x0"] = x0
        st.session_state["lotka_ec_y0"] = y0
        st.session_state["lotka_ec_tiempo"] = tiempo


def _guardar_simulacion(simulacion, parametros):
    """Guarda la simulación y propone el escenario alternativo (α · 1,5)."""
    st.session_state["lotka_simulacion"] = simulacion
    st.session_state["lotka_error"] = None
    st.session_state["lotka_escenario_alternativo"] = None
    st.session_state["lotka_alt_alpha"] = round(parametros["alpha"] * 1.5, 6)
    st.session_state["lotka_alt_beta"] = float(parametros["beta"])
    st.session_state["lotka_alt_delta"] = float(parametros["delta"])
    st.session_state["lotka_alt_gamma"] = float(parametros["gamma"])


def _pizarra_ecuaciones():
    """Pizarra del modelo: el estudiante escribe las dos ecuaciones."""
    base = EJEMPLOS_ECUACIONES[next(iter(EJEMPLOS_ECUACIONES))]
    for clave, valor in (
        ("lotka_ec_presas", base[0]), ("lotka_ec_depredadores", base[1]),
        ("lotka_ec_x0", base[2]), ("lotka_ec_y0", base[3]),
        ("lotka_ec_tiempo", base[4]), ("lotka_ec_pasos", 1200),
    ):
        st.session_state.setdefault(clave, valor)

    st.write(
        "Escribe o pega las dos ecuaciones del sistema con los valores "
        "numéricos de los parámetros. Usa **x** para las presas, **y** para "
        "los depredadores y * para multiplicar. El programa identifica α, β, "
        "δ y γ, desarrolla el análisis paso a paso con SymPy y simula el "
        "sistema con Runge-Kutta 4."
    )

    st.selectbox(
        "Ejemplos (seleccionar carga las ecuaciones y las condiciones iniciales):",
        ["— Selecciona un ejemplo —", *EJEMPLOS_ECUACIONES],
        key="lotka_ec_ejemplo",
        on_change=_cargar_ejemplo_ecuaciones,
    )

    col_x, col_y = st.columns(2)
    texto_presas = col_x.text_input(
        "dx/dt  (presas) =", key="lotka_ec_presas",
        help="Forma: αx − βxy. Ejemplo: 0.1*x - 0.02*x*y",
    )
    texto_depredadores = col_y.text_input(
        "dy/dt  (depredadores) =", key="lotka_ec_depredadores",
        help="Forma: δxy − γy. Ejemplo: 0.01*x*y - 0.1*y",
    )

    st.markdown("**Vista previa**")
    vista = []
    for nombre, texto in (("x", texto_presas), ("y", texto_depredadores)):
        try:
            expresion = parsear_expresion(texto.rsplit("=", 1)[-1])
            vista.append(rf"\frac{{d{nombre}}}{{dt}} = " + sp.latex(expresion))
        except Exception:
            vista.append(None)
    if all(vista):
        st.latex(r"\begin{cases}" + r"\\[4pt]".join(vista) + r"\end{cases}")
    else:
        st.caption("Completa las dos ecuaciones para ver la vista previa.")

    st.markdown("**Condiciones iniciales y tiempo**")
    col1, col2, col3, col4 = st.columns(4)
    x0 = col1.number_input("Presas iniciales x(0)", min_value=0.0,
                           key="lotka_ec_x0")
    y0 = col2.number_input("Depredadores iniciales y(0)", min_value=0.0,
                           key="lotka_ec_y0")
    tiempo_final = col3.number_input("Tiempo de simulación", min_value=0.001,
                                     key="lotka_ec_tiempo")
    pasos = col4.number_input("Puntos de cálculo", min_value=100,
                              max_value=20000, step=100, key="lotka_ec_pasos")

    if st.button("RESOLVER PASO A PASO Y SIMULAR", type="primary",
                 width="stretch", key="lotka_ec_resolver"):
        st.session_state["lotka_analisis"] = None
        st.session_state["lotka_ec_error"] = None
        try:
            analisis = analizar_ecuaciones_lotka(texto_presas, texto_depredadores)
            parametros = analisis["parametros"]
            errores = validar_parametros(
                parametros["alpha"], parametros["beta"], parametros["delta"],
                parametros["gamma"], x0, y0, tiempo_final, int(pasos),
            )
            if errores:
                raise ValueError(" ".join(errores))

            simulacion = simular_lotka_volterra(
                **parametros, presas0=x0, depredadores0=y0,
                tiempo_final=tiempo_final, pasos=int(pasos),
            )
            analisis["condiciones"] = {
                "x0": float(x0), "y0": float(y0),
                "tiempo": float(tiempo_final), "pasos": int(pasos),
                "h": float(tiempo_final) / int(pasos),
            }
            st.session_state["lotka_analisis"] = analisis
            _guardar_simulacion(simulacion, parametros)
        except ValueError as error:
            st.session_state["lotka_ec_error"] = str(error)
            st.session_state["lotka_simulacion"] = None
            st.session_state["lotka_escenario_alternativo"] = None

    if st.session_state.get("lotka_ec_error"):
        st.error(st.session_state["lotka_ec_error"])

    analisis = st.session_state.get("lotka_analisis")
    if analisis:
        _mostrar_procedimiento(analisis)


def _mostrar_procedimiento(analisis):
    """Desarrollo paso a paso de las ecuaciones ingresadas."""
    st.subheader("Procedimiento paso a paso")

    numero = 0
    for numero, paso in enumerate(analisis["pasos"], start=1):
        st.markdown(f"**Paso {numero}. {paso['titulo']}**")
        st.write(paso["texto"])
        for formula in paso["latex"]:
            st.latex(formula)

    p = analisis["parametros"]
    c = analisis["condiciones"]
    ejemplo = ejemplo_numerico(p["alpha"], p["beta"], p["delta"], p["gamma"],
                               c["x0"], c["y0"], c["h"])
    k1, k2, k3, k4 = ejemplo["k"]

    st.markdown(f"**Paso {numero + 1}. Primer paso de Runge-Kutta 4**")
    st.write(
        f"El sistema no tiene solución en fórmulas elementales, así que se "
        f"aproxima numéricamente. Desde el estado inicial "
        f"(x₀, y₀) = ({c['x0']:g}, {c['y0']:g}) y con paso "
        f"h = {c['tiempo']:g}/{c['pasos']} = {c['h']:.4g}, RK4 calcula cuatro "
        "pendientes y las promedia:"
    )
    vector = lambda v: rf"\begin{{pmatrix}} {v[0]:.5g} \\ {v[1]:.5g} \end{{pmatrix}}"
    st.latex(rf"k_1 = {vector(k1)},\quad k_2 = {vector(k2)},\quad "
             rf"k_3 = {vector(k3)},\quad k_4 = {vector(k4)}")
    st.latex(r"u_1 = u_0 + \frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4) = "
             + vector(ejemplo["rk4"]))

    st.markdown(f"**Paso {numero + 2}. Simulación completa**")
    st.write(
        f"Se repite el paso anterior {c['pasos']} veces hasta t = {c['tiempo']:g}. "
        "NumPy guarda todos los valores: con ellos se construyen las gráficas, "
        "la tabla y el análisis de las secciones D, E y F."
    )
    st.success(
        "Procedimiento terminado. Los resultados de la simulación están a "
        "continuación."
    )


def _formulario_simulacion():
    st.header("C. Pizarra del modelo y parámetros")
    st.write(
        "Ingresa el modelo de una de estas dos formas: escribiendo las "
        "ecuaciones en la pizarra (con desarrollo paso a paso) o escribiendo "
        "directamente los parámetros."
    )
    pestana_ecuaciones, pestana_parametros = st.tabs([
        "Escribir las ecuaciones (pizarra)", "Escribir los parámetros",
    ])
    with pestana_ecuaciones:
        _pizarra_ecuaciones()
    with pestana_parametros:
        _formulario_parametros()


def _formulario_parametros():
    st.write(
        "Elige los parámetros y las poblaciones iniciales. Los valores "
        "propuestos producen un ciclo con equilibrio en (10, 5) y, con un "
        "tiempo de 200, se observan dos ciclos completos. Todos los valores "
        "deben ser positivos."
    )

    with st.form("lotka_formulario"):
        st.markdown("**Parámetros del modelo**")
        col1, col2, col3, col4 = st.columns(4)

        alpha = col1.number_input(
            "α · Crecimiento de presas", min_value=0.0, value=0.10,
            step=0.01, key="lotka_alpha",
            help="Rapidez con la que se reproducen las presas sin depredadores.",
        )
        beta = col2.number_input(
            "β · Depredación", min_value=0.0, value=0.02,
            step=0.005, key="lotka_beta",
            help="Efecto de cada encuentro con un depredador sobre las presas.",
        )
        delta = col3.number_input(
            "δ · Crecimiento de depredadores", min_value=0.0, value=0.01,
            step=0.005, key="lotka_delta",
            help="Cuánto crecen los depredadores por cada presa consumida.",
        )
        gamma = col4.number_input(
            "γ · Mortalidad de depredadores", min_value=0.0, value=0.10,
            step=0.01, key="lotka_gamma",
            help="Rapidez con la que mueren los depredadores sin alimento.",
        )

        st.markdown("**Condiciones iniciales y tiempo**")
        col1, col2, col3, col4 = st.columns(4)

        presas0 = col1.number_input(
            "Presas iniciales x(0)", min_value=0.0, value=40.0,
            key="lotka_presas0",
        )
        depredadores0 = col2.number_input(
            "Depredadores iniciales y(0)", min_value=0.0, value=9.0,
            key="lotka_depredadores0",
        )
        tiempo_final = col3.number_input(
            "Tiempo de simulación", min_value=0.001, value=200.0,
            key="lotka_tiempo",
        )
        pasos = col4.number_input(
            "Puntos de cálculo", min_value=100, max_value=20000,
            value=1200, step=100, key="lotka_pasos",
            help="Más puntos = paso h más pequeño y mayor precisión.",
        )

        ejecutar = st.form_submit_button(
            "SIMULAR LOTKA-VOLTERRA",
            type="primary",
            width="stretch",
        )

    if ejecutar:
        errores = validar_parametros(
            alpha, beta, delta, gamma, presas0, depredadores0,
            tiempo_final, int(pasos),
        )

        if errores:
            st.session_state["lotka_simulacion"] = None
            st.session_state["lotka_escenario_alternativo"] = None
            st.session_state["lotka_error"] = " ".join(errores)
            ejecutar = False

    if ejecutar:
        try:
            simulacion = simular_lotka_volterra(
                alpha=alpha,
                beta=beta,
                delta=delta,
                gamma=gamma,
                presas0=presas0,
                depredadores0=depredadores0,
                tiempo_final=tiempo_final,
                pasos=int(pasos),
            )

            _guardar_simulacion(simulacion, simulacion["parametros"])
            st.session_state["lotka_analisis"] = None

        except Exception as error:
            st.session_state["lotka_simulacion"] = None
            st.session_state["lotka_error"] = str(error)
            st.session_state["lotka_escenario_alternativo"] = None

    if st.session_state.get("lotka_error"):
        st.error(st.session_state["lotka_error"])


# ============================================================
# RESULTADOS
# ============================================================

def _que_observamos(lineas):
    """Recuadro «¿Qué observamos en esta gráfica?» con texto calculado."""
    with st.container(border=True):
        st.markdown("**¿Qué observamos en esta gráfica?**")
        st.markdown("\n".join(f"- {linea}" for linea in lineas))


def _seccion_graficas(simulacion, equilibrio, lectura):
    tiempo = simulacion["tiempo"]
    presas = simulacion["presas"]
    depredadores = simulacion["depredadores"]
    eq_presas, eq_depredadores = (
        equilibrio["coexistencia"]
        if equilibrio["coexistencia"] is not None
        else (None, None)
    )

    st.subheader("1. Población de presas respecto al tiempo")
    figura = _figura_serie(
        tiempo, presas, "Presas x(t)", "Presas", "#4F46E5", eq_presas
    )
    st.pyplot(figura, width="stretch")
    plt.close(figura)
    _que_observamos(lectura["presas"])

    st.subheader("2. Población de depredadores respecto al tiempo")
    figura = _figura_serie(
        tiempo, depredadores, "Depredadores y(t)", "Depredadores",
        "#E76F51", eq_depredadores,
    )
    st.pyplot(figura, width="stretch")
    plt.close(figura)
    _que_observamos(lectura["depredadores"])

    st.subheader("3. Comparación de ambas poblaciones")
    figura = crear_grafica_lotka_volterra(tiempo, presas, depredadores)
    st.pyplot(figura, width="stretch")
    plt.close(figura)
    _que_observamos(lectura["comparativa"])

    st.subheader("4. Diagrama de fase depredador-presa")
    figura_fase = crear_plano_fase_lotka(presas, depredadores)

    if equilibrio["coexistencia"] is not None:
        eje_fase = figura_fase.axes[0]
        eje_fase.scatter(
            [eq_presas], [eq_depredadores],
            color="#111827", marker="*", s=180, zorder=4,
            label="Equilibrio (γ/δ, α/β)",
        )
        eje_fase.legend()

    st.pyplot(figura_fase, width="stretch")
    plt.close(figura_fase)
    _que_observamos(lectura["fase"])


def _seccion_tabla(simulacion, lectura):
    tabla = pd.DataFrame({
        "Tiempo": simulacion["tiempo"],
        "Población de presas": simulacion["presas"],
        "Población de depredadores": simulacion["depredadores"],
    })

    st.dataframe(tabla, width="stretch", hide_index=True, height=360)

    with st.container(border=True):
        st.markdown("**Interpretación de los datos**")
        st.markdown("\n".join(f"- {linea}" for linea in lectura["tabla"]))

    st.download_button(
        "DESCARGAR RESULTADOS CSV",
        data=tabla.to_csv(index=False).encode("utf-8-sig"),
        file_name="resultados_lotka_volterra.csv",
        mime="text/csv",
        width="stretch",
    )


def _seccion_analisis(simulacion, parametros, lectura):
    observaciones = analizar_simulacion(
        simulacion,
        parametros["alpha"],
        parametros["beta"],
        parametros["delta"],
        parametros["gamma"],
    )

    st.markdown("**¿Qué sucede con las poblaciones?**")
    for observacion in observaciones:
        st.write(f"- {observacion}")

    st.markdown("**¿Qué pasa si cambian los parámetros?**")
    st.table({
        "Cambio": [
            "Aumenta α (crecen más las presas)",
            "Aumenta β (más depredación)",
            "Aumenta δ (los depredadores aprovechan más)",
            "Aumenta γ (mueren más depredadores)",
            "Cambian las poblaciones iniciales",
        ],
        "Efecto en el equilibrio (γ/δ, α/β)": [
            "Sube el equilibrio de depredadores α/β.",
            "Baja el equilibrio de depredadores α/β.",
            "Baja el equilibrio de presas γ/δ.",
            "Sube el equilibrio de presas γ/δ.",
            "No cambia el equilibrio.",
        ],
        "Efecto en el ciclo": [
            "Ciclos más rápidos.",
            "Menos depredadores en promedio.",
            "Menos presas en promedio.",
            "Ciclos más rápidos y más presas en promedio.",
            "Cambian la amplitud y el período del ciclo.",
        ],
    })

    st.markdown("**¿Qué sucede al cambiar las condiciones iniciales?**")
    st.write(
        "El equilibrio no depende de las poblaciones iniciales, solo de los "
        "parámetros. Lo que cambia es el tamaño del ciclo: cuanto más lejos "
        "del equilibrio empiezan las poblaciones, más amplias son las "
        "oscilaciones y más largo es cada ciclo."
    )

    st.markdown("**Relación entre los números y las gráficas**")
    st.write(
        "Cada fila de la tabla es un punto de las gráficas: la columna de "
        "presas dibuja la primera curva, la de depredadores la segunda y las "
        "dos columnas juntas, leídas como pares (x, y), forman el diagrama "
        "de fase."
    )

    st.markdown("**Conclusiones de esta simulación**")
    for conclusion in lectura["conclusiones"]:
        st.write(f"- {conclusion}")

    st.info(
        "La simulación usa una aproximación numérica (RK4); sus resultados "
        "dependen de los parámetros y de las condiciones iniciales."
    )


def _pestana_escenarios(simulacion, parametros):
    st.write(
        "Compara la simulación con un escenario alternativo. Por defecto se "
        "aumenta un 50 % la tasa de crecimiento de las presas (α); puedes "
        "cambiar cualquiera de los parámetros."
    )

    for clave, valor in (
        ("lotka_alt_alpha", parametros["alpha"] * 1.5),
        ("lotka_alt_beta", parametros["beta"]),
        ("lotka_alt_delta", parametros["delta"]),
        ("lotka_alt_gamma", parametros["gamma"]),
    ):
        if clave not in st.session_state:
            st.session_state[clave] = float(valor)

    col_a, col_b, col_d, col_g = st.columns(4)

    alt_alpha = col_a.number_input(
        "α alternativo", min_value=0.0, step=0.01,
        format="%.4f", key="lotka_alt_alpha",
    )
    alt_beta = col_b.number_input(
        "β alternativo", min_value=0.0, step=0.005,
        format="%.4f", key="lotka_alt_beta",
    )
    alt_delta = col_d.number_input(
        "δ alternativo", min_value=0.0, step=0.005,
        format="%.4f", key="lotka_alt_delta",
    )
    alt_gamma = col_g.number_input(
        "γ alternativo", min_value=0.0, step=0.01,
        format="%.4f", key="lotka_alt_gamma",
    )

    if st.button(
        "CALCULAR Y COMPARAR ESCENARIO ALTERNATIVO",
        type="primary",
        width="stretch",
        key="lotka_comparar",
    ):
        try:
            st.session_state["lotka_escenario_alternativo"] = (
                simular_lotka_volterra(
                    alpha=alt_alpha,
                    beta=alt_beta,
                    delta=alt_delta,
                    gamma=alt_gamma,
                    presas0=simulacion["iniciales"]["presas"],
                    depredadores0=simulacion["iniciales"]["depredadores"],
                    tiempo_final=float(simulacion["tiempo"][-1]),
                    pasos=len(simulacion["tiempo"]),
                )
            )
        except Exception as error:
            st.session_state["lotka_escenario_alternativo"] = None
            st.error(
                f"No fue posible calcular el escenario alternativo: {error}"
            )

    escenario = st.session_state.get("lotka_escenario_alternativo")

    if escenario is None:
        return

    p_alt = escenario["parametros"]
    eq_base = puntos_equilibrio(**parametros)["coexistencia"]
    eq_alt = puntos_equilibrio(**p_alt)["coexistencia"]

    st.success("Escenario alternativo calculado correctamente.")

    col_base, col_alt = st.columns(2)
    if eq_base is not None:
        col_base.metric(
            "Equilibrio original",
            f"({eq_base[0]:.4g}, {eq_base[1]:.4g})",
        )
    if eq_alt is not None:
        col_alt.metric(
            "Equilibrio alternativo",
            f"({eq_alt[0]:.4g}, {eq_alt[1]:.4g})",
        )

    _mostrar_figura(
        crear_grafica_comparacion_lotka(
            simulacion,
            escenario,
            f"α={p_alt['alpha']:g}, β={p_alt['beta']:g}, "
            f"δ={p_alt['delta']:g}, γ={p_alt['gamma']:g}",
        ),
        "Línea continua: escenario original. Línea discontinua: escenario "
        "alternativo.",
    )

    comparacion = pd.DataFrame({
        "Tiempo": simulacion["tiempo"],
        "Presas - escenario original": simulacion["presas"],
        "Presas - escenario alternativo": escenario["presas"],
        "Depredadores - escenario original": simulacion["depredadores"],
        "Depredadores - escenario alternativo": escenario["depredadores"],
    })

    st.dataframe(comparacion, width="stretch", hide_index=True)


def render_lotka_volterra():
    """Página completa del modelo depredador-presa de Lotka-Volterra."""

    informacion = informacion_modelo()

    st.title("Modelo matemático Lotka-Volterra")
    st.caption(
        "Modelo depredador-presa · sistema de ecuaciones diferenciales "
        "resuelto con SymPy (equilibrios) y NumPy (simulación RK4)"
    )

    # A y B: teoría
    _seccion_que_es(informacion)
    _seccion_formulacion(informacion)
    _seccion_funcionamiento()
    _seccion_equilibrios()
    _seccion_ejemplos()

    # C: parámetros
    st.divider()
    _formulario_simulacion()

    simulacion = st.session_state.get("lotka_simulacion")

    if simulacion is None:
        st.info(
            "Escribe las ecuaciones en la pizarra (o los parámetros) y pulsa "
            "el botón para ver las gráficas, la tabla y el análisis."
        )
        return

    parametros = simulacion["parametros"]
    equilibrio = puntos_equilibrio(**parametros)
    lectura = interpretar_simulacion(simulacion)

    # D: resultados
    st.divider()
    st.header("D. Resultados de la simulación")

    col1, col2, col3, col4 = st.columns(4)

    if equilibrio["coexistencia"] is not None:
        col1.metric(
            "Equilibrio (x*, y*)",
            f"({equilibrio['coexistencia'][0]:.4g}, "
            f"{equilibrio['coexistencia'][1]:.4g})",
        )
    else:
        col1.metric("Equilibrio (x*, y*)", "No definido")

    col2.metric("Máximo de presas", f"{np.max(simulacion['presas']):.4g}")
    col3.metric(
        "Máximo de depredadores", f"{np.max(simulacion['depredadores']):.4g}"
    )
    col4.metric(
        "Período estimado",
        f"{lectura['periodo']:.4g}" if lectura["periodo"] else "Aumenta el tiempo",
    )

    resumen = pd.DataFrame({
        "Indicador": [
            "Población inicial de presas",
            "Población inicial de depredadores",
            "Población final de presas",
            "Población final de depredadores",
            "Máxima población de presas",
            "Máxima población de depredadores",
        ],
        "Valor": [
            simulacion["presas"][0],
            simulacion["depredadores"][0],
            simulacion["presas"][-1],
            simulacion["depredadores"][-1],
            max(simulacion["presas"]),
            max(simulacion["depredadores"]),
        ],
    })

    st.dataframe(resumen, width="stretch", hide_index=True)

    _seccion_graficas(simulacion, equilibrio, lectura)

    # E: tabla
    st.divider()
    st.header("E. Tabla de resultados")
    _seccion_tabla(simulacion, lectura)

    # F: análisis
    st.divider()
    st.header("F. Análisis de resultados")
    _seccion_analisis(simulacion, parametros, lectura)

    with st.expander("Comparar con otro escenario", expanded=False):
        _pestana_escenarios(simulacion, parametros)



def _estimar_periodo(tiempo, valores):
    """
    Estima el período de oscilación como el promedio de la
    distancia temporal entre máximos locales consecutivos.
    Devuelve None si la simulación no contiene al menos dos máximos.
    """
    valores = np.asarray(valores, dtype=float)
    tiempo = np.asarray(tiempo, dtype=float)

    if valores.size < 3:
        return None

    es_maximo = (valores[1:-1] > valores[:-2]) & (valores[1:-1] >= valores[2:])
    tiempos_maximos = tiempo[1:-1][es_maximo]

    if tiempos_maximos.size < 2:
        return None

    return float(np.mean(np.diff(tiempos_maximos)))


# ============================================================
# CACHÉ: los ejemplos fijos se calculan una sola vez
# ============================================================

_ejemplo_numerico_cache = st.cache_data(show_spinner=False, max_entries=64)(ejemplo_numerico)
_casos_extremos_cache = st.cache_data(show_spinner=False, max_entries=64)(casos_extremos)
_equilibrios_simbolicos_cache = st.cache_data(show_spinner=False, max_entries=64)(equilibrios_simbolicos)
