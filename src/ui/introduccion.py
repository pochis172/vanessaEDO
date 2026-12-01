"""
Introducción a las ecuaciones diferenciales.

Todos los ejemplos se calculan con SymPy (orden, solución general,
solución particular y verificación) y NumPy (tabla y gráfica); ninguno
está escrito a mano.  Los cálculos fijos se guardan en caché para que
la página se abra rápido.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import sympy as sp


t = sp.Symbol("t", real=True)
x = sp.Symbol("x", real=True)
C = sp.Symbol("C")
C1 = sp.Symbol("C1")
y = sp.Function("y")


# ============================================================
# LÓGICA (sin Streamlit)
# ============================================================

def ejemplos_de_orden():
    """Ecuaciones de ejemplo con su orden calculado por SymPy (ode_order)."""
    ecuaciones = [
        ("Crecimiento exponencial", sp.Eq(y(x).diff(x), 3 * y(x))),
        ("Ecuación lineal", sp.Eq(y(x).diff(x) + 2 * y(x), x)),
        ("Oscilador armónico", sp.Eq(y(x).diff(x, 2) + y(x), 0)),
        ("Tercer orden", sp.Eq(y(x).diff(x, 3) - x * y(x).diff(x), sp.exp(x))),
    ]
    return [
        {"nombre": nombre, "ecuacion": ecuacion,
         "orden": sp.ode_order(ecuacion, y(x))}
        for nombre, ecuacion in ecuaciones
    ]


def ejemplo_ilustrado(valores_c=(-4, -2, 0, 2, 4)):
    """
    Resuelve dy/dx = 2x paso a paso y evalúa la familia y = x² + C
    con NumPy para la tabla y la gráfica.
    """
    ecuacion = sp.Eq(y(x).diff(x), 2 * x)
    integral_izquierda = sp.integrate(1, y(x))
    integral_derecha = sp.integrate(2 * x, x)
    general = sp.dsolve(ecuacion, y(x))
    verifica, _ = sp.checkodesol(ecuacion, general)

    familia = general.rhs
    constante = sorted(familia.free_symbols - {x}, key=str)[0]
    xs = np.linspace(-3, 3, 13)
    curvas = {
        c: sp.lambdify(x, familia.subs(constante, c), "numpy")(xs) * np.ones_like(xs)
        for c in valores_c
    }
    return {
        "ecuacion": ecuacion,
        "integral_izquierda": integral_izquierda,
        "integral_derecha": integral_derecha,
        "general": general,
        "verifica": bool(verifica),
        "xs": xs,
        "curvas": curvas,
    }


def ejemplo_solucion_general_y_particular(x0=0, y0=2):
    """y' = 3y: solución general, particular y verificación con checkodesol."""
    ecuacion = sp.Eq(y(x).diff(x), 3 * y(x))
    general = sp.dsolve(ecuacion, y(x))
    particular = sp.dsolve(ecuacion, y(x), ics={y(x0): y0})
    verifica_general, _ = sp.checkodesol(ecuacion, general)
    verifica_particular, _ = sp.checkodesol(ecuacion, particular)
    return {
        "ecuacion": ecuacion, "general": general, "particular": particular,
        "x0": x0, "y0": y0,
        "verifica_general": bool(verifica_general),
        "verifica_particular": bool(verifica_particular),
    }


def verificar_por_sustitucion():
    """Comprueba paso a paso que y = C1·e^{3x} satisface y' = 3y."""
    candidata = C1 * sp.exp(3 * x)
    derivada = sp.diff(candidata, x)
    lado_derecho = 3 * candidata
    diferencia = sp.simplify(derivada - lado_derecho)
    return {
        "candidata": candidata, "derivada": derivada,
        "lado_derecho": lado_derecho, "diferencia": diferencia,
        "es_solucion": diferencia == 0,
    }


# Versiones en caché (los datos de entrada son fijos).
_orden_cache = st.cache_data(show_spinner=False)(ejemplos_de_orden)
_ilustrado_cache = st.cache_data(show_spinner=False)(ejemplo_ilustrado)
_general_cache = st.cache_data(show_spinner=False)(ejemplo_solucion_general_y_particular)
_sustitucion_cache = st.cache_data(show_spinner=False)(verificar_por_sustitucion)


# ============================================================
# INTERFAZ
# ============================================================

def render_introduccion():
    st.title("Introducción a las ecuaciones diferenciales")

    st.markdown(
        "Una **ecuación diferencial** es una ecuación que relaciona una "
        "función desconocida con una o más de sus derivadas. Resolverla "
        "significa encontrar la función que cumple esa relación."
    )
    st.latex(r"\frac{dy}{dx}=f(x,y)")
    st.markdown(
        "- **y** es la función que se busca (variable dependiente).\n"
        "- **x** es la variable respecto a la cual se deriva (variable "
        "independiente).\n"
        "- **dy/dx** es la derivada: la rapidez con la que cambia y cuando "
        "cambia x.\n"
        "- **f(x, y)** es la regla que indica cuánto vale esa rapidez en cada "
        "punto."
    )

    # --------------------------------------------------------
    st.header("1. Conceptos básicos")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            "**Ecuación diferencial ordinaria (EDO).** La función "
            "desconocida depende de **una sola** variable independiente. "
            "Si dependiera de varias, sería una ecuación en derivadas "
            "parciales (EDP).\n\n"
            "**Variable dependiente.** La función que se busca, "
            "normalmente *y*.\n\n"
            "**Variable independiente.** La variable respecto a la cual "
            "se deriva, normalmente *x* o *t*."
        )
    with col2:
        st.markdown(
            "**Orden.** El de la derivada más alta que aparece.\n\n"
            "**Grado.** El exponente de la derivada de mayor orden, "
            "cuando la ecuación es un polinomio en sus derivadas. "
            "Por ejemplo, (y'')³ + y' = x es de orden 2 y grado 3.\n\n"
            "**Ecuación lineal.** y y sus derivadas aparecen con "
            "exponente 1 y no se multiplican entre sí."
        )

    # --------------------------------------------------------
    st.header("2. Ejemplo ilustrado: dy/dx = 2x")
    datos = _ilustrado_cache()

    col_proc, col_graf = st.columns([1, 1.15], gap="large")
    with col_proc:
        with st.container(border=True):
            st.markdown("**Ecuación inicial**")
            st.latex(sp.latex(datos["ecuacion"]))
            st.markdown("**1. Se separan las variables:** dy = 2x dx")
            st.markdown("**2. Se integran ambos lados (SymPy):**")
            st.latex(r"\int dy = \int 2x\,dx \;\Rightarrow\; y = "
                     + sp.latex(datos["integral_derecha"]) + " + C")
            st.markdown("**3. Solución general calculada con dsolve:**")
            st.latex(sp.latex(datos["general"]))
            if datos["verifica"]:
                st.success("SymPy verificó (checkodesol) que es solución.")
        st.markdown(
            "**¿Qué representa C?** Al integrar aparece una constante "
            "arbitraria: cualquier valor de C da una función cuya derivada "
            "es 2x. Por eso la solución no es una sola curva sino una "
            "**familia de soluciones**."
        )

    with col_graf:
        figura = go.Figure()
        for c, valores in datos["curvas"].items():
            figura.add_trace(go.Scatter(
                x=datos["xs"], y=valores, mode="lines",
                name=f"C = {c}", line=dict(width=3),
            ))
        figura.update_layout(
            title="Familia de soluciones y = x² + C",
            xaxis_title="x", yaxis_title="y",
            height=430, margin=dict(t=60, l=10, r=10, b=10),
            legend_title_text="Constante",
        )
        st.plotly_chart(figura, width="stretch")
        st.caption(
            "Cada curva es una solución distinta: todas tienen la misma forma "
            "(una parábola) porque su pendiente en cada x es 2x, y solo se "
            "desplazan hacia arriba o hacia abajo según el valor de C. Una "
            "condición inicial, por ejemplo y(0) = 2, elige una sola curva "
            "(la de C = 2)."
        )

    tabla = pd.DataFrame({"x": datos["xs"][::2]})
    for c, valores in datos["curvas"].items():
        tabla[f"y (C = {c})"] = valores[::2]
    st.markdown("**Tabla de valores calculada con NumPy**")
    st.dataframe(tabla, hide_index=True, width="stretch")

    # --------------------------------------------------------
    st.header("3. Orden de una ecuación (calculado con SymPy)")
    st.caption("El orden de cada ecuación lo obtiene SymPy con ode_order.")
    for ejemplo in _orden_cache():
        col_a, col_b = st.columns([3, 1])
        col_a.latex(sp.latex(ejemplo["ecuacion"]))
        col_b.markdown(f"**Orden {ejemplo['orden']}** · {ejemplo['nombre']}")
    st.info(
        "Todos los métodos de VanessaEDO trabajan con ecuaciones de "
        "**primer orden**: la derivada más alta es y'."
    )

    # --------------------------------------------------------
    st.header("4. Solución general, condición inicial y solución particular")
    datos = _general_cache()
    st.markdown("Considera la ecuación:")
    st.latex(sp.latex(datos["ecuacion"]))
    st.markdown(
        "**Solución general.** Contiene una constante arbitraria *C₁*: "
        "representa una **familia** de curvas, todas soluciones."
    )
    st.latex(sp.latex(datos["general"]))
    st.markdown(
        "**Condición inicial.** Un valor conocido de la función en un "
        "punto. Selecciona una sola curva de la familia:"
    )
    st.latex(rf"y({datos['x0']}) = {datos['y0']}")
    st.markdown(
        "**Solución particular.** Se obtiene sustituyendo la condición "
        "inicial en la solución general y despejando la constante:"
    )
    st.latex(sp.latex(datos["particular"]))
    if datos["verifica_general"] and datos["verifica_particular"]:
        st.success(
            "SymPy verificó (checkodesol) que ambas expresiones satisfacen "
            "la ecuación diferencial."
        )

    # --------------------------------------------------------
    st.header("5. ¿Cómo se verifica una solución?")
    verificacion = _sustitucion_cache()
    st.markdown("Se deriva la función propuesta y se sustituye en la ecuación:")
    st.latex(r"y=" + sp.latex(verificacion["candidata"]))
    st.latex(r"y'=" + sp.latex(verificacion["derivada"]))
    st.latex(r"3y=" + sp.latex(verificacion["lado_derecho"]))
    st.latex(r"y'-3y=" + sp.latex(verificacion["diferencia"]))
    if verificacion["es_solucion"]:
        st.success("La diferencia es 0, por lo tanto la función es solución.")

    # --------------------------------------------------------
    st.header("6. Aplicaciones")
    st.markdown(
        "- **Crecimiento y decaimiento:** poblaciones, interés compuesto, "
        "desintegración radiactiva (y' = ky).\n"
        "- **Enfriamiento de Newton:** T' = k(T − Tₐ).\n"
        "- **Circuitos eléctricos RL y RC.**\n"
        "- **Mezclas** en tanques.\n"
        "- **Dinámica de poblaciones:** el modelo depredador-presa de "
        "Lotka-Volterra, desarrollado en este programa."
    )

    # --------------------------------------------------------
    st.header("7. Métodos disponibles en VanessaEDO")
    st.table({
        "Método": [
            "Variables separables", "Lineales de primer orden",
            "Factor integrante", "Exactas", "No exactas",
            "Factor integrante para no exactas",
        ],
        "Forma de la ecuación": [
            "dy/dx = f(x)·g(y)", "y' + P(x)·y = Q(x)",
            "μ(x) = e^(∫P(x)dx)", "M dx + N dy = 0 con ∂M/∂y = ∂N/∂x",
            "M dx + N dy = 0 con ∂M/∂y ≠ ∂N/∂x",
            "μ(x) o μ(y) que vuelve exacta la ecuación",
        ],
        "Idea principal": [
            "Separar x e y y integrar cada lado",
            "Llevar a forma estándar e identificar P y Q",
            "Multiplicar por μ para integrar directamente",
            "Hallar la función potencial F(x,y) = C",
            "Comprobar que no se cumple la condición de exactitud",
            "Multiplicar por μ y resolver como exacta",
        ],
    })
