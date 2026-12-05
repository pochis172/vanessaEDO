
import streamlit as st
import sympy as sp

from src.core.parser import x
from src.metodos.motor_factor_integrante import resolver_factor_integrante
from src.ui.ejercicios import mostrar_ejercicio_opcion_multiple
from src.ui.graficas_metodos import (
    crear_grafica_factor_metodo,
    crear_grafica_familia_metodo,
    crear_grafica_solucion_metodo,
    mostrar_grafica_metodo,
)
from src.ui.contenido_metodos import FACTOR_INTEGRANTE
from src.ui.didactica import (
    explicar_pizarra,
    mostrar_guia_metodo,
    titulo_seccion,
)
from src.ui.ejemplos_metodos import mostrar_ejemplo_lineal
from src.ui.pizarra import (
    mostrar_teclado_matematico,
    mostrar_formula_ingresada,
    mostrar_vista_previa_matematica,
)


def render_factor_integrante():

    st.title("Factor integrante")

    mostrar_guia_metodo(FACTOR_INTEGRANTE)

    # ==========================================================
    # D. EJEMPLO RESUELTO (calculado con el motor)
    # ==========================================================

    titulo_seccion("D")

    mostrar_ejemplo_lineal(
        "dy/dx + 2*x*y = x",
        0,
        1,
        r"y'+2xy=x,\qquad y(0)=1",
        enfoque="factor",
        intervalo=(-3, 3),
    )

    # ==========================================================
    # 4. EJERCICIO DE APRENDIZAJE
    # ==========================================================

    titulo_seccion("E")

    mostrar_ejercicio_opcion_multiple(
        "factor_integrante_ejercicio_1",
        "Para la ecuación y' - 3y = 0, ¿qué factor integrante corresponde?",
        [
            "e^(3x)",
            "e^(-3x)",
            "3x",
        ],
        "e^(-3x)",
        (
            "El coeficiente de y es P(x) = -3. "
            "Por tanto, μ(x) = e^(∫ -3 dx) = e^(-3x)."
        ),
    )

    st.subheader("Práctica adicional")

    st.write(
        "Multiplica la ecuación y' - 3y = 0 por el factor integrante "
        "correspondiente. Después, reconoce la derivada de producto "
        "e integra para encontrar la solución."
    )

    st.latex(r"y'-3y=0")

    st.latex(r"\mu(x)=e^{-3x}")

    st.latex(r"e^{-3x}y'-3e^{-3x}y=0")

    st.latex(r"(e^{-3x}y)'=0")

    # ==========================================================
    # 5. CALCULADORA INTERACTIVA
    # ==========================================================

    st.divider()

    titulo_seccion("F")

    explicar_pizarra(
        "y' + P(x)*y = Q(x)",
        "y' + 2*x*y = x",
    )

    ejemplos_factor = {
        "Coeficientes constantes": "y' + 2*y = exp(x)",
        "Término independiente polinómico": "y' + 3*y = x",
        "Coeficiente variable": "y' + x*y = x",
        "Coeficiente cuadrático": "y' + x**2*y = x",
        "Función seno": "y' + 2*y = sin(x)",
        "Función coseno": "y' + x*y = cos(x)",
        "Coeficiente negativo": "y' - 3*y = 0",
        "Función exponencial": "y' + exp(x)*y = 1",
    }

    def limpiar_resultado_factor():
        st.session_state["factor_integrante_resultado"] = None
        st.session_state["factor_integrante_error"] = None

    def cargar_ejemplo_factor():
        nombre = st.session_state.get(
            "factor_integrante_ejemplo"
        )

        if nombre in ejemplos_factor:
            st.session_state["factor_integrante_ecuacion"] = (
                ejemplos_factor[nombre]
            )

            st.session_state["factor_integrante_resultado"] = None
            st.session_state["factor_integrante_error"] = None

    if "factor_integrante_ecuacion" not in st.session_state:
        st.session_state["factor_integrante_ecuacion"] = ""

    if "factor_integrante_ejemplo" not in st.session_state:
        st.session_state["factor_integrante_ejemplo"] = (
            "Seleccionar un ejemplo"
        )

    if "factor_integrante_resultado" not in st.session_state:
        st.session_state["factor_integrante_resultado"] = None

    if "factor_integrante_error" not in st.session_state:
        st.session_state["factor_integrante_error"] = None

    st.text_area(
        "Escribe o pega tu ecuación diferencial:",
        key="factor_integrante_ecuacion",
        height=110,
        placeholder="Ejemplo: y' + 2*y = x",
        on_change=limpiar_resultado_factor,
    )

    # Ejemplos orientativos, justo debajo del campo de escritura.
    st.selectbox(
        "Ejemplos orientativos (seleccionar carga la ecuación):",
        options=[
            "Seleccionar un ejemplo"
        ] + list(ejemplos_factor.keys()),
        key="factor_integrante_ejemplo",
        on_change=cargar_ejemplo_factor,
    )

    with st.expander("Teclado matemático", expanded=False):
        mostrar_teclado_matematico("factor_integrante_ecuacion", "factor_pagina")

    texto = st.session_state["factor_integrante_ecuacion"]

    if texto.strip():
        mostrar_vista_previa_matematica(texto, "factor")
    else:
        st.info("Completa la ecuación para visualizarla.")

    if texto.strip():
        mostrar_formula_ingresada(texto)
    else:
        st.caption("Aún no se ha ingresado una ecuación.")

    st.subheader("Elementos de la ecuación")

    st.table(
        {
            "Elemento": [
                "P(x)",
                "Q(x)",
                "μ(x)",
                "μ(x)y",
            ],
            "Función en el método": [
                "Coeficiente de y en la forma estándar.",
                "Término independiente.",
                "Multiplicador que convierte el lado izquierdo en una derivada de producto.",
                "Producto cuya derivada es μ(x)Q(x).",
            ],
        }
    )

    st.subheader("Condición inicial")

    usar_ci = st.checkbox(
        "Utilizar condición inicial",
        key="factor_integrante_usar_ci",
    )

    col1, col2 = st.columns(2)

    with col1:
        x0 = st.number_input(
            "Valor de x₀",
            value=0.0,
            key="factor_integrante_x0",
            disabled=not usar_ci,
        )

    with col2:
        y0 = st.number_input(
            "Valor de y(x₀)",
            value=1.0,
            key="factor_integrante_y0",
            disabled=not usar_ci,
        )

    if st.button(
        "Analizar y resolver ecuación",
        type="primary",
        key="factor_integrante_resolver",
        use_container_width=True,
    ):

        if not texto.strip():
            st.warning("Primero escribe o selecciona una ecuación.")

        else:
            try:
                resultado_nuevo = resolver_factor_integrante(
                    texto,
                    usar_ci,
                    x0,
                    y0,
                )

                st.session_state[
                    "factor_integrante_resultado"
                ] = resultado_nuevo

                st.session_state[
                    "factor_integrante_error"
                ] = None

            except Exception as error:
                st.session_state[
                    "factor_integrante_resultado"
                ] = None

                st.session_state[
                    "factor_integrante_error"
                ] = str(error)

    # ==========================================================
    # 6. RESULTADO Y PROCEDIMIENTO DINÁMICO CON SYMPY
    # ==========================================================

    error = st.session_state.get(
        "factor_integrante_error"
    )

    if error:
        st.error("No fue posible resolver la ecuación ingresada.")
        st.caption(error)

    resultado = st.session_state.get(
        "factor_integrante_resultado"
    )

    if resultado is None:
        return

    singularidades = resultado.get(
        "singularidades_x",
        (),
    )

    if singularidades:
        st.warning(
            "La ecuación tiene puntos donde la normalización o los "
            "coeficientes no están definidos. La solución debe "
            "interpretarse por intervalos que no incluyan esos puntos."
        )

        st.latex(
            r"x\notin "
            + sp.latex(sp.FiniteSet(*singularidades))
        )

    P = resultado["P"]
    Q = resultado["Q"]
    mu = resultado["factor_integrante"]

    st.divider()

    titulo_seccion("G", "procedimiento paso a paso con SymPy")

    st.markdown("### Paso 1. Identificar P(x) y Q(x)")

    st.write(
        "Se organiza la ecuación en la forma estándar "
        "y' + P(x)y = Q(x)."
    )

    st.latex(r"P(x)=" + sp.latex(P))
    st.latex(r"Q(x)=" + sp.latex(Q))

    st.markdown("### Paso 2. Integrar P(x)")

    integral_P = sp.integrate(P, x)

    st.write(
        "Integramos el coeficiente P(x), que será el exponente "
        "del factor integrante."
    )

    st.latex(
        r"\int P(x)\,dx="
        + sp.latex(integral_P)
    )

    st.markdown("### Paso 3. Calcular el factor integrante")

    st.latex(
        r"\mu(x)=e^{\int P(x)\,dx}"
    )

    st.latex(
        r"\boxed{\mu(x)="
        + sp.latex(mu)
        + r"}"
    )

    st.markdown("### Paso 4. Multiplicar toda la ecuación")

    st.write(
        "Multiplicamos cada término de la ecuación original "
        "por el factor integrante."
    )

    st.latex(
        sp.latex(mu)
        + r"y'+"
        + sp.latex(sp.simplify(mu * P))
        + r"y="
        + sp.latex(sp.simplify(mu * Q))
    )

    st.markdown("### Paso 5. Reconocer la derivada de producto")

    st.latex(
        r"("
        + sp.latex(mu)
        + r"y)'="
        + sp.latex(sp.simplify(mu * Q))
    )

    st.write(
        "El lado izquierdo corresponde a la derivada del producto "
        "μ(x)y(x), porque μ'(x) = P(x)μ(x)."
    )

    st.markdown("### Paso 6. Integrar ambos lados")

    st.latex(
        r"\int\mu(x)Q(x)\,dx="
        + sp.latex(resultado["integral"])
    )

    st.markdown("### Paso 7. Obtener la solución general")

    st.latex(
        sp.latex(resultado["solucion_general"])
    )

    if resultado.get("solucion_particular") is not None:

        st.markdown("### Paso 8. Solución particular")

        st.latex(
            sp.latex(resultado["solucion_particular"])
        )

    for supuesto in resultado.get("supuestos") or ():
        st.info(supuesto)

    st.markdown("### Verificación de la solución")

    if resultado.get("verificada"):
        st.success(
            "SymPy verificó la solución en la ecuación original."
        )
    else:
        st.warning(
            "SymPy no pudo confirmar simbólicamente la solución. "
            "Es necesario revisar el resultado."
        )

    # ==========================================================
    # 7. TABLA DEL PROCEDIMIENTO
    # ==========================================================

    st.subheader("Tabla del procedimiento")

    st.table(
        {
            "Número de paso": [
                1,
                2,
                3,
                4,
                5,
                6,
            ],
            "Operación": [
                "Identificar P(x) y Q(x)",
                "Integrar P(x)",
                "Calcular μ(x)",
                "Multiplicar la ecuación",
                "Integrar μ(x)Q(x)",
                "Verificar la solución",
            ],
            "Resultado": [
                f"P(x)={sp.sstr(P)}, Q(x)={sp.sstr(Q)}",
                sp.sstr(integral_P),
                sp.sstr(mu),
                sp.sstr(sp.simplify(mu * Q)),
                sp.sstr(resultado["integral"]),
                (
                    "Satisfecha"
                    if resultado.get("verificada")
                    else "No confirmada"
                ),
            ],
            "Explicación": [
                "Identifica la forma estándar de la ecuación.",
                "Construye el exponente del factor integrante.",
                "Calcula el multiplicador correspondiente.",
                "Permite reconocer la derivada de un producto.",
                "Integra para despejar la función desconocida.",
                "Comprueba la solución en la ecuación original.",
            ],
        }
    )

    # ==========================================================
    # 8. GRÁFICA DE LA SOLUCIÓN INGRESADA
    # ==========================================================

    st.subheader("Gráfica de la solución")

    if resultado.get("solucion_particular") is not None:

        figura = crear_grafica_solucion_metodo(
            resultado["solucion_particular"],
            inicio=-5,
            fin=5,
            punto_inicial=(x0, y0) if usar_ci else None,
        )

        mostrar_grafica_metodo(
            figura,
            "Solución particular de la ecuación ingresada.",
        )

    else:

        figura = crear_grafica_familia_metodo(
            resultado["solucion_general"],
            -5,
            5,
        )

        mostrar_grafica_metodo(
            figura,
            "Curvas representativas de la familia de soluciones.",
        )

    st.subheader("Gráfica del factor integrante")

    figura_mu = crear_grafica_factor_metodo(
        mu,
        inicio=-5,
        fin=5,
    )

    mostrar_grafica_metodo(
        figura_mu,
        "Comportamiento del factor integrante μ(x) de la ecuación ingresada.",
    )


render_semana4_factor_integrante = render_factor_integrante
