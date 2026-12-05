import streamlit as st
import sympy as sp

from src.metodos.lineales import resolver_lineal
from src.ui.ejercicios import mostrar_ejercicio_opcion_multiple
from src.ui.graficas_metodos import (
    crear_grafica_familia_metodo,
    crear_grafica_solucion_metodo,
    mostrar_grafica_metodo,
)
from src.ui.contenido_metodos import LINEALES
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


def render_ecuaciones_lineales():

    st.title("Ecuaciones lineales de primer orden")

    mostrar_guia_metodo(LINEALES)

    # =========================================================
    # D. EJEMPLO RESUELTO (calculado con el motor)
    # =========================================================

    titulo_seccion("D")

    mostrar_ejemplo_lineal(
        "dy/dx + 2*y = x",
        0,
        1,
        r"y'+2y=x,\qquad y(0)=1",
    )

    # =========================================================
    # 7. EJERCICIO CON RETROALIMENTACION
    # =========================================================

    titulo_seccion("E")

    st.write(
        "Comprueba lo aprendido seleccionando la respuesta correcta."
    )

    mostrar_ejercicio_opcion_multiple(
        "lineal_ejercicio_1",
        "En y' + 3y = 6, ¿cuál es el factor integrante?",
        ["e^(3x)", "e^(-3x)", "3e^x"],
        "e^(3x)",
        "P(x)=3. Por tanto, el factor integrante es "
        "mu(x)=e^(integral de 3 dx)=e^(3x).",
    )

    st.markdown("### Práctica adicional")

    st.write(
        "Resuelve la siguiente ecuación utilizando el factor integrante:"
    )

    st.latex(r"y'+3y=6,\qquad y(0)=1")

    # =========================================================
    # 8. PIZARRA MATEMATICA
    # =========================================================

    st.divider()

    titulo_seccion("F")

    explicar_pizarra(
        "y' + P(x)*y = Q(x)",
        "y' + 2*y = x",
    )

    ejemplos_lineales = {
        "Coeficientes constantes": "y' + 3*y = 6",
        "Coeficiente variable": "y' + x*y = x^2",
        "Coeficiente polinómico": "y' + x^2*y = x",
        "Coeficiente racional": "y' + (1/x)*y = x",
        "Función exponencial": "y' + 2*y = exp(x)",
        "Función seno": "y' + 2*y = sin(x)",
        "Función coseno": "y' + x*y = cos(x)",
        "Término polinómico": "y' - 2*y = x^2 + 3*x",
        "Coeficiente trigonométrico": "y' + sin(x)*y = x",
        "Coeficiente exponencial": "y' + exp(x)*y = 1",
        "Función logarítmica": "y' + log(x)*y = x",
    }

    # Funcion para cargar el ejemplo seleccionado.
    def cargar_ejemplo_lineal():

        nombre = st.session_state.get(
            "ecuaciones_lineales_ejemplo"
        )

        if nombre in ejemplos_lineales:

            st.session_state[
                "ecuacion_lineal_manual"
            ] = ejemplos_lineales[nombre]

            st.session_state[
                "ecuaciones_lineales_resultado"
            ] = None

            st.session_state[
                "ecuaciones_lineales_error"
            ] = None

    # Inicializar el campo de escritura.
    if "ecuacion_lineal_manual" not in st.session_state:
        st.session_state["ecuacion_lineal_manual"] = ""

    if "ecuaciones_lineales_ejemplo" not in st.session_state:
        st.session_state["ecuaciones_lineales_ejemplo"] = (
            "Seleccionar un ejemplo"
        )

    # Campo para escribir o pegar la ecuacion.
    st.text_area(
        "Escribe o pega tu ecuación diferencial:",
        key="ecuacion_lineal_manual",
        height=110,
        placeholder="Ejemplo: y' + 3*y = 6",
    )

    # Ejemplos orientativos, justo debajo del campo de escritura.
    st.selectbox(
        "O selecciona una ecuación de ejemplo:",
        options=[
            "Seleccionar un ejemplo"
        ] + list(ejemplos_lineales.keys()),
        key="ecuaciones_lineales_ejemplo",
        on_change=cargar_ejemplo_lineal,
    )

    with st.expander("Teclado matemático", expanded=False):
        mostrar_teclado_matematico("ecuacion_lineal_manual", "lineal_pagina")

    # Recuperar el contenido actual del campo.
    texto = st.session_state["ecuacion_lineal_manual"]

    # Vista previa de la ecuacion.
    if texto.strip():

        try:
            mostrar_vista_previa_matematica(texto, "lineales")
            mostrar_formula_ingresada(texto)

        except Exception as error:
            st.info(
                "La fórmula está escrita, pero no fue posible "
                "generar su vista previa."
            )
            st.caption(str(error))

    # =========================================================
    # 9. CONDICION INICIAL
    # =========================================================

    st.markdown("### Condición inicial (opcional)")

    usar_ci = st.checkbox(
        "Utilizar condición inicial",
        key="ecuaciones_lineales_usar_ci",
    )

    col1, col2 = st.columns(2)

    x0 = col1.number_input(
        "Valor de x0",
        value=0.0,
        key="ecuaciones_lineales_x0",
        disabled=not usar_ci,
    )

    y0 = col2.number_input(
        "Valor de y(x0)",
        value=1.0,
        key="ecuaciones_lineales_y0",
        disabled=not usar_ci,
    )

    # =========================================================
    # 10. BOTON PARA RESOLVER
    # =========================================================

    if st.button(
        "Analizar y resolver ecuación",
        type="primary",
        key="ecuaciones_lineales_resolver",
        width="stretch",
    ):

        if not texto.strip():

            st.warning(
                "Primero escribe una ecuación o selecciona un ejemplo."
            )

        else:

            try:

                resultado_calculado = resolver_lineal(
                    texto,
                    usar_ci,
                    x0,
                    y0,
                )

                st.session_state[
                    "ecuaciones_lineales_resultado"
                ] = resultado_calculado

                st.session_state[
                    "ecuaciones_lineales_error"
                ] = None

            except Exception as error:

                st.session_state[
                    "ecuaciones_lineales_resultado"
                ] = None

                st.session_state[
                    "ecuaciones_lineales_error"
                ] = str(error)

    # =========================================================
    # 11. ERRORES Y RESULTADOS
    # =========================================================

    error = st.session_state.get(
        "ecuaciones_lineales_error"
    )

    if error:
        st.error(error)

    resultado = st.session_state.get(
        "ecuaciones_lineales_resultado"
    )

    if resultado is None:
        return

    singularidades = resultado.get(
        "singularidades_x",
        (),
    )

    if singularidades:

        st.warning(
            "La ecuación tiene puntos singulares. La solución "
            "debe analizarse por intervalos donde sus coeficientes "
            "estén definidos. Revisa también la condición inicial."
        )

        st.latex(
            r"x\notin "
            + sp.latex(sp.FiniteSet(*singularidades))
        )

    # =========================================================
    # 12. PROCEDIMIENTO DINAMICO CON SYMPY
    # =========================================================

    st.divider()

    titulo_seccion("G", "procedimiento generado con SymPy")

    st.write(
        "Estos son los pasos calculados para la ecuación que "
        "ingresaste en la pizarra matemática."
    )

    st.markdown("### 1. Identificar y clasificar la ecuación")

    st.write(
        "La ecuación se expresa en la forma estándar "
        "y' + P(x)y = Q(x). El sistema debe comprobar que "
        "el coeficiente de y' pueda normalizarse."
    )

    st.markdown("### 2. Identificar P(x) y Q(x)")

    st.latex("P(x)=" + sp.latex(resultado["P"]))
    st.latex("Q(x)=" + sp.latex(resultado["Q"]))

    st.markdown("### 3. Calcular el factor integrante")

    st.latex(
        r"\mu(x)="
        + sp.latex(resultado["factor_integrante"])
    )

    mu = resultado["factor_integrante"]

    st.markdown("### 4. Multiplicar la ecuación")

    st.latex(
        sp.latex(mu)
        + r"y'+"
        + sp.latex(
            sp.simplify(mu * resultado["P"])
        )
        + r"y="
        + sp.latex(
            sp.simplify(mu * resultado["Q"])
        )
    )

    st.markdown("### 5. Reconocer la derivada de producto")

    st.latex(
        r"(\mu(x)y)'="
        + sp.latex(
            sp.simplify(mu * resultado["Q"])
        )
    )

    st.markdown("### 6. Integrar y despejar y")

    st.latex(
        r"\int\mu(x)Q(x)\,dx="
        + sp.latex(resultado["integral"])
    )

    st.latex(
        sp.latex(resultado["solucion_general"])
    )

    if resultado.get("solucion_particular") is not None:

        st.markdown("### 7. Aplicar la condición inicial")

        st.latex(
            sp.latex(resultado["solucion_particular"])
        )

    # =========================================================
    # 13. VERIFICACION
    # =========================================================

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

    # =========================================================
    # 14. TABLA DEL PROCEDIMIENTO
    # =========================================================

    st.subheader("Tabla del procedimiento")

    x_simbolo = sp.Symbol("x", real=True)

    st.table(
        {
            "Numero de paso": [
                1, 2, 3, 4, 5, 6
            ],
            "Operacion": [
                "Llevar a la forma estándar",
                "Identificar coeficientes",
                "Integrar P(x)",
                "Calcular factor integrante",
                "Integrar mu(x)Q(x)",
                "Verificar por sustitucion",
            ],
            "Resultado": [
                "y' + P(x)y = Q(x)",
                (
                    f"P(x)={sp.sstr(resultado['P'])}, "
                    f"Q(x)={sp.sstr(resultado['Q'])}"
                ),
                sp.sstr(
                    sp.integrate(
                        resultado["P"],
                        x_simbolo,
                    )
                ),
                sp.sstr(
                    resultado["factor_integrante"]
                ),
                sp.sstr(resultado["integral"]),
                (
                    "Satisfecha"
                    if resultado.get("verificada")
                    else "No confirmada"
                ),
            ],
            "Explicacion": [
                "Organizar la ecuación.",
                "Identificar P(x) y Q(x).",
                "Calcular la integral de P(x).",
                "Obtener el factor integrante.",
                "Integrar para encontrar la solución.",
                "Comprobar la ecuación original.",
            ],
        }
    )

    # =========================================================
    # 15. GRAFICA DEL EJERCICIO INGRESADO
    # =========================================================

    st.subheader("Gráfica del ejercicio")

    if resultado.get("solucion_particular") is not None:

        figura = crear_grafica_solucion_metodo(
            resultado["solucion_particular"],
            inicio=-5,
            fin=5,
            punto_inicial=(
                (x0, y0)
                if usar_ci
                else None
            ),
        )

        mostrar_grafica_metodo(
            figura,
            "Solución particular de la ecuación ingresada.",
        )

    elif resultado.get("solucion_general") is not None:

        mostrar_grafica_metodo(
            crear_grafica_familia_metodo(
                resultado["solucion_general"],
                -5,
                5,
            ),
            "Familia de soluciones de la ecuación ingresada.",
        )


render_semana3_lineales = render_ecuaciones_lineales