
import streamlit as st
import sympy as sp

from src.core.condiciones_iniciales import calcular_constante_inicial
from src.core.parser import x, y
from src.metodos.exactas import extraer_mn, resolver_exacta
from src.ui.ejercicios import mostrar_ejercicio_opcion_multiple
from src.ui.graficas_metodos import (
    crear_curvas_nivel_metodo,
    mostrar_grafica_metodo,
)
from src.ui.contenido_metodos import EXACTAS
from src.ui.didactica import (
    explicar_pizarra,
    mostrar_guia_metodo,
    titulo_seccion,
)
from src.ui.ejemplos_metodos import mostrar_ejemplo_exacta
from src.ui.pizarra import (
    mostrar_teclado_matematico,
    mostrar_formula_ingresada,
    mostrar_vista_previa_matematica,
)


def render_ecuaciones_exactas():

    st.title("Ecuaciones exactas")

    mostrar_guia_metodo(EXACTAS)

    # ==========================================================
    # D. EJEMPLO RESUELTO (calculado con el motor)
    # ==========================================================

    titulo_seccion("D")

    mostrar_ejemplo_exacta(
        "(2*x+y)dx + (x+2*y)dy = 0",
        r"(2x+y)\,dx+(x+2y)\,dy=0",
    )

    # ==========================================================
    # 7. EJERCICIO CON RETROALIMENTACIÓN
    # ==========================================================

    titulo_seccion("E")

    mostrar_ejercicio_opcion_multiple(
        "exactas_ejercicio_1",
        "Para M=x+y y N=x+2y, ¿la ecuación es exacta?",
        [
            "Sí, porque M_y=1 y N_x=1",
            "No, porque M_y=1 y N_x=2",
            "No se puede decidir con derivadas parciales",
        ],
        "Sí, porque M_y=1 y N_x=1",
        (
            "La derivada parcial de M=x+y respecto de y es 1. "
            "La derivada parcial de N=x+2y respecto de x también es 1. "
            "Como M_y=N_x, la ecuación es exacta."
        ),
    )

    st.subheader("Práctica adicional")

    st.write(
        "Resuelve la siguiente ecuación diferencial mediante una "
        "función potencial y comprueba sus dos derivadas parciales:"
    )

    st.latex(r"x\,dx+y\,dy=0")

    st.write("Pista: identifica M=x y N=y.")

    st.latex(r"M_y=0,\qquad N_x=0")

    st.latex(
        r"F(x,y)=\int x\,dx+g(y)"
    )

    st.latex(
        r"F(x,y)=\frac{x^2}{2}+\frac{y^2}{2}"
    )

    st.latex(
        r"\boxed{x^2+y^2=C}"
    )

    # ==========================================================
    # 8. CALCULADORA INTERACTIVA
    # ==========================================================

    st.divider()

    titulo_seccion("F")

    explicar_pizarra(
        "M(x,y)dx + N(x,y)dy = 0",
        "(2*x+y)dx + (x+2*y)dy = 0",
    )

    ejemplos_exactas = {
        "Ejemplo polinómico": (
            "(2*x+y)dx+(x+2*y)dy=0"
        ),
        "Ejemplo con términos constantes": (
            "(2*x*y+3)dx+(x**2+4*y)dy=0"
        ),
        "Ejemplo con coeficientes lineales": (
            "(y+2*x)dx+(x+2*y)dy=0"
        ),
        "Ejemplo sencillo": (
            "x*dx+y*dy=0"
        ),
        "Ejemplo con potencias": (
            "(3*x**2+y)dx+(x+2*y)dy=0"
        ),
    }

    def limpiar_resultado_exactas():
        st.session_state["ecuaciones_exactas_resultado"] = None
        st.session_state["ecuaciones_exactas_constante"] = None
        st.session_state["ecuaciones_exactas_condicion"] = None
        st.session_state["ecuaciones_exactas_analisis"] = None
        st.session_state["ecuaciones_exactas_error"] = None

    def cargar_ejemplo_exactas():
        nombre = st.session_state.get(
            "ecuaciones_exactas_ejemplo"
        )

        if nombre in ejemplos_exactas:
            st.session_state["ecuaciones_exactas_ecuacion"] = (
                ejemplos_exactas[nombre]
            )

            limpiar_resultado_exactas()

    if "ecuaciones_exactas_ecuacion" not in st.session_state:
        st.session_state["ecuaciones_exactas_ecuacion"] = ""

    if "ecuaciones_exactas_ejemplo" not in st.session_state:
        st.session_state["ecuaciones_exactas_ejemplo"] = (
            "Seleccionar un ejemplo"
        )

    if "ecuaciones_exactas_resultado" not in st.session_state:
        st.session_state["ecuaciones_exactas_resultado"] = None

    if "ecuaciones_exactas_constante" not in st.session_state:
        st.session_state["ecuaciones_exactas_constante"] = None

    if "ecuaciones_exactas_condicion" not in st.session_state:
        st.session_state["ecuaciones_exactas_condicion"] = None

    if "ecuaciones_exactas_analisis" not in st.session_state:
        st.session_state["ecuaciones_exactas_analisis"] = None

    if "ecuaciones_exactas_error" not in st.session_state:
        st.session_state["ecuaciones_exactas_error"] = None

    st.text_area(
        "Escribe o pega tu ecuación diferencial:",
        key="ecuaciones_exactas_ecuacion",
        height=110,
        placeholder="Ejemplo: (2*x+y)dx+(x+2*y)dy=0",
        on_change=limpiar_resultado_exactas,
    )

    # Ejemplos orientativos, justo debajo del campo de escritura.
    st.selectbox(
        "Ejemplos orientativos (seleccionar carga la ecuación):",
        options=[
            "Seleccionar un ejemplo"
        ] + list(ejemplos_exactas.keys()),
        key="ecuaciones_exactas_ejemplo",
        on_change=cargar_ejemplo_exactas,
    )

    with st.expander("Teclado matemático", expanded=False):
        mostrar_teclado_matematico("ecuaciones_exactas_ecuacion", "exacta_pagina")

    texto = st.session_state["ecuaciones_exactas_ecuacion"]

    if texto.strip():
        mostrar_vista_previa_matematica(texto, "exactas")
    else:
        st.info("Completa la ecuación para visualizarla.")

    if texto.strip():
        mostrar_formula_ingresada(texto)
    else:
        st.caption("Aún no se ha ingresado una ecuación.")

    st.subheader("Condición inicial")

    usar_condicion = st.checkbox(
        "Utilizar condición inicial",
        key="ecuaciones_exactas_usar_ci",
    )

    col_x0, col_y0 = st.columns(2)

    with col_x0:
        x0 = st.number_input(
            "Valor de x₀",
            value=0.0,
            key="ecuaciones_exactas_x0",
            disabled=not usar_condicion,
        )

    with col_y0:
        y0 = st.number_input(
            "Valor de y₀",
            value=1.0,
            key="ecuaciones_exactas_y0",
            disabled=not usar_condicion,
        )

    if st.button(
        "Analizar y resolver ecuación",
        type="primary",
        key="ecuaciones_exactas_resolver",
        use_container_width=True,
    ):

        if not texto.strip():
            st.warning(
                "Primero escribe o selecciona una ecuación."
            )

        else:
            try:
                M, N = extraer_mn(texto)

                My = sp.simplify(sp.diff(M, y))
                Nx = sp.simplify(sp.diff(N, x))

                st.session_state["ecuaciones_exactas_analisis"] = {
                    "M": M,
                    "N": N,
                    "My": My,
                    "Nx": Nx,
                }

                if sp.simplify(My - Nx) == 0:

                    resultado_nuevo = resolver_exacta(texto)

                    constante = None

                    if usar_condicion:
                        constante = calcular_constante_inicial(
                            resultado_nuevo["potencial"],
                            x0,
                            y0,
                            (M, N),
                        )

                    st.session_state[
                        "ecuaciones_exactas_resultado"
                    ] = resultado_nuevo

                    st.session_state[
                        "ecuaciones_exactas_constante"
                    ] = constante

                    st.session_state[
                        "ecuaciones_exactas_condicion"
                    ] = (
                        (x0, y0)
                        if usar_condicion
                        else None
                    )

                    st.session_state[
                        "ecuaciones_exactas_error"
                    ] = None

                else:

                    st.session_state[
                        "ecuaciones_exactas_resultado"
                    ] = None

                    st.session_state[
                        "ecuaciones_exactas_constante"
                    ] = None

                    st.session_state[
                        "ecuaciones_exactas_condicion"
                    ] = None

                    st.session_state[
                        "ecuaciones_exactas_error"
                    ] = (
                        "La ecuación no cumple la condición "
                        "M_y = N_x; por lo tanto, no es exacta."
                    )

            except Exception as error:
                st.session_state[
                    "ecuaciones_exactas_resultado"
                ] = None

                st.session_state[
                    "ecuaciones_exactas_constante"
                ] = None

                st.session_state[
                    "ecuaciones_exactas_condicion"
                ] = None

                st.session_state[
                    "ecuaciones_exactas_analisis"
                ] = None

                st.session_state[
                    "ecuaciones_exactas_error"
                ] = str(error)

    # ==========================================================
    # 9. COMPROBACIÓN DE EXACTITUD
    # ==========================================================

    analisis = st.session_state.get(
        "ecuaciones_exactas_analisis"
    )

    if analisis is not None:

        st.divider()

        st.header("Comprobación de exactitud con SymPy")

        st.latex(
            r"M(x,y)=" + sp.latex(analisis["M"])
        )

        st.latex(
            r"N(x,y)=" + sp.latex(analisis["N"])
        )

        st.latex(
            r"\frac{\partial M}{\partial y}="
            + sp.latex(analisis["My"])
        )

        st.latex(
            r"\frac{\partial N}{\partial x}="
            + sp.latex(analisis["Nx"])
        )

        if sp.simplify(
            analisis["My"] - analisis["Nx"]
        ) == 0:

            st.success(
                "La ecuación es exacta porque M_y = N_x."
            )

        else:

            st.error(
                "La ecuación no es exacta porque M_y es diferente de N_x."
            )

    error = st.session_state.get(
        "ecuaciones_exactas_error"
    )

    if error:
        st.warning(error)

    # ==========================================================
    # 10. PROCEDIMIENTO DINÁMICO CON SYMPY
    # ==========================================================

    resultado = st.session_state.get(
        "ecuaciones_exactas_resultado"
    )

    if resultado is None:
        return

    st.divider()

    titulo_seccion("G", "procedimiento paso a paso con SymPy")

    integral_m = sp.integrate(
        resultado["M"],
        x,
    )

    st.markdown("### Paso 1. Identificar M(x,y) y N(x,y)")

    st.latex(
        r"M(x,y)=" + sp.latex(resultado["M"])
    )

    st.latex(
        r"N(x,y)=" + sp.latex(resultado["N"])
    )

    st.markdown("### Paso 2. Calcular las derivadas parciales")

    st.latex(
        r"M_y="
        + sp.latex(sp.diff(resultado["M"], y))
    )

    st.latex(
        r"N_x="
        + sp.latex(sp.diff(resultado["N"], x))
    )

    st.markdown("### Paso 3. Comprobar la condición de exactitud")

    st.latex(
        r"M_y=N_x"
    )

    st.success(
        "La ecuación cumple la condición de exactitud."
    )

    st.markdown("### Paso 4. Integrar M respecto de x")

    st.write(
        "Integramos M respecto de x. La constante de integración "
        "puede depender de y."
    )

    st.latex(
        r"\int M(x,y)\,dx="
        + sp.latex(integral_m)
    )

    st.markdown("### Paso 5. Encontrar g'(y)")

    derivada_parcial = sp.diff(
        integral_m,
        y,
    )

    diferencia = sp.simplify(
        resultado["N"] - derivada_parcial
    )

    st.latex(
        r"g'(y)=N(x,y)-\frac{\partial}{\partial y}"
        r"\left(\int M(x,y)\,dx\right)"
    )

    st.latex(
        r"g'(y)=" + sp.latex(diferencia)
    )

    st.markdown("### Paso 6. Integrar g'(y)")

    g_y = sp.integrate(
        diferencia,
        y,
    )

    st.latex(
        r"g(y)=" + sp.latex(g_y)
    )

    st.markdown("### Paso 7. Construir la función potencial")

    st.latex(
        r"F(x,y)="
        + sp.latex(resultado["potencial"])
    )

    st.markdown("### Solución general")

    st.latex(
        sp.latex(resultado["solucion_general"])
    )

    # ==========================================================
    # 11. CONDICIÓN INICIAL
    # ==========================================================

    condicion = st.session_state.get(
        "ecuaciones_exactas_condicion"
    )

    if condicion is not None:

        x_inicial, y_inicial = condicion

        valor_constante = st.session_state[
            "ecuaciones_exactas_constante"
        ]

        st.markdown("### Aplicación de la condición inicial")

        st.write(
            "Sustituimos los valores iniciales en la función "
            "potencial para determinar la constante C."
        )

        st.latex(
            r"C=F("
            + sp.latex(sp.nsimplify(x_inicial))
            + ","
            + sp.latex(sp.nsimplify(y_inicial))
            + ")="
            + sp.latex(valor_constante)
        )

        st.latex(
            sp.latex(resultado["potencial"])
            + "="
            + sp.latex(valor_constante)
        )

    # ==========================================================
    # 12. VERIFICACIÓN
    # ==========================================================

    st.markdown("### Verificación de la función potencial")

    if resultado.get("potencial_verificado"):

        st.success(
            "Las derivadas parciales de la función potencial "
            "reproducen M(x,y) y N(x,y)."
        )

    else:

        st.warning(
            "La función potencial requiere verificación adicional."
        )

    st.write("Comprobamos las dos derivadas:")

    st.latex(
        r"\frac{\partial F}{\partial x}="
        + sp.latex(sp.diff(resultado["potencial"], x))
    )

    st.latex(
        r"\frac{\partial F}{\partial y}="
        + sp.latex(sp.diff(resultado["potencial"], y))
    )

    # ==========================================================
    # 13. TABLA DEL PROCEDIMIENTO
    # ==========================================================

    st.subheader("Tabla del procedimiento")

    st.table(
        {
            "Número de paso": list(range(1, 8)),
            "Operación": [
                "Identificar M(x,y) y N(x,y)",
                "Calcular M_y y N_x",
                "Comprobar la exactitud",
                "Integrar M respecto de x",
                "Determinar g'(y)",
                "Construir F(x,y)",
                "Verificar y escribir F=C",
            ],
            "Resultado": [
                (
                    f"M={sp.sstr(resultado['M'])}, "
                    f"N={sp.sstr(resultado['N'])}"
                ),
                (
                    f"M_y={sp.sstr(sp.diff(resultado['M'], y))}, "
                    f"N_x={sp.sstr(sp.diff(resultado['N'], x))}"
                ),
                "Exacta",
                sp.sstr(integral_m),
                sp.sstr(diferencia),
                sp.sstr(resultado["potencial"]),
                sp.sstr(resultado["solucion_general"]),
            ],
            "Explicación": [
                "Son los coeficientes asociados a dx y dy.",
                "Se comparan las derivadas parciales cruzadas.",
                "La igualdad permite construir una función potencial.",
                "Produce una parte de F(x,y).",
                "Se resta a N la derivada parcial de la integral anterior.",
                "Se suma la parte integrada y g(y).",
                "Las derivadas del potencial deben recuperar M y N.",
            ],
        }
    )

    # ==========================================================
    # 14. GRÁFICA DE LA SOLUCIÓN INGRESADA
    # ==========================================================

    st.subheader("Representación gráfica de la solución")

    figura = crear_curvas_nivel_metodo(
        resultado["potencial"]
    )

    mostrar_grafica_metodo(
        figura,
        "Cada curva representa una solución distinta de la familia F(x,y)=C.",
    )


render_semana5_exactas = render_ecuaciones_exactas
