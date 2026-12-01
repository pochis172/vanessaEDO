
import streamlit as st
import sympy as sp

from src.core.condiciones_iniciales import calcular_constante_inicial
from src.core.forma_diferencial import extraer_mn
from src.metodos.motor_factor_integrante_no_exactas import (
    analizar_factor_integrante as analizar_ecuacion,
    resolver_potencial_transformado as _resolver_potencial_factor,
)
from src.ui.ejercicios import mostrar_ejercicio_opcion_multiple
from src.ui.graficas_metodos import (
    crear_curvas_nivel_metodo,
    mostrar_grafica_metodo,
)
from src.ui.contenido_metodos import FACTOR_INTEGRANTE_NO_EXACTAS
from src.ui.didactica import (
    explicar_pizarra,
    mostrar_guia_metodo,
    titulo_seccion,
)
from src.ui.pizarra import (
    mostrar_formula_ingresada,
    mostrar_pizarra_matematica,
    mostrar_vista_previa_matematica,
)

from src.core.parser import x, y  # mismos símbolos que el analizador


# ============================================================
# 3. FUNCIÓN PARA PRESENTAR LOS EJEMPLOS RESUELTOS
# ============================================================

def _mostrar_ejemplo_resuelto(titulo, M, N, variable):

    resultado = analizar_ecuacion(M, N, variable)

    st.subheader(titulo)

    st.markdown("**Ecuación diferencial:**")

    st.latex(
        sp.latex(M) + r"\,dx + " + sp.latex(N) + r"\,dy = 0"
    )

    st.markdown("**Paso 1. Identificar M y N y comprobar la exactitud.**")

    st.latex(
        r"M_y=" + sp.latex(resultado["My"])
        + r",\qquad N_x=" + sp.latex(resultado["Nx"])
    )

    if resultado["exacta"]:
        st.info("La ecuación ya es exacta. No necesita factor integrante.")
        return

    st.success("La ecuación no es exacta. Se puede buscar un factor integrante.")

    st.markdown("**Paso 2. Calcular el cociente correspondiente.**")

    if variable == "x":
        st.latex(
            r"\frac{M_y-N_x}{N}="
            + sp.latex(resultado["cociente"])
        )
    else:
        st.latex(
            r"\frac{N_x-M_y}{M}="
            + sp.latex(resultado["cociente"])
        )

    if resultado.get("factor") is None:
        st.warning(resultado.get("razon"))
        return

    st.markdown(
        "**Paso 3. Integrar el cociente y obtener el factor integrante.**"
    )

    st.latex(
        r"\int "
        + sp.latex(resultado["cociente"])
        + r"\,d"
        + variable
        + "="
        + sp.latex(resultado["integral_factor"])
    )

    st.latex(
        r"\mu(" + variable + ")="
        + sp.latex(resultado["factor"])
    )

    st.markdown(
        "**Paso 4. Multiplicar los coeficientes y comprobar la nueva exactitud.**"
    )

    st.latex(
        r"\widetilde M="
        + sp.latex(resultado["muM"])
        + r",\qquad \widetilde N="
        + sp.latex(resultado["muN"])
    )

    st.latex(
        r"\widetilde M_y="
        + sp.latex(resultado["muMy"])
        + r",\qquad \widetilde N_x="
        + sp.latex(resultado["muNx"])
    )

    if resultado.get("verificacion") is not True:
        st.warning(resultado.get("razon"))
        return

    st.success("La ecuación transformada es exacta.")

    solucion = _resolver_potencial_factor(resultado)

    if solucion is None:
        st.warning("No fue posible construir la función potencial.")
        return

    st.markdown("**Paso 5. Construir la función potencial y la solución general.**")

    st.latex(
        r"F(x,y)=" + sp.latex(solucion["potencial"])
    )

    st.latex(
        sp.latex(solucion["solucion_general"])
    )

    st.success(
        "La función potencial superó la verificación simbólica "
        "de sus dos derivadas parciales."
    )


# ============================================================
# 4. INTERFAZ PRINCIPAL DEL MÓDULO
# ============================================================

def render_factor_integrante_no_exactas():

    st.title("Factor integrante en ecuaciones no exactas")

    mostrar_guia_metodo(FACTOR_INTEGRANTE_NO_EXACTAS)

    titulo_seccion("D")

    # --------------------------------------------------------
    # SECCIÓN 3. EJEMPLO A: FACTOR μ(x)
    # --------------------------------------------------------

    st.subheader("Ejemplo A · Factor integrante μ(x)")

    st.write(
        "Resolver la siguiente ecuación diferencial:"
    )

    st.latex(
        r"y\,dx+2x\,dy=0"
    )

    _mostrar_ejemplo_resuelto(
        "Desarrollo del ejemplo A",
        y,
        2 * x,
        "x",
    )

    # --------------------------------------------------------
    # SECCIÓN 4. EJEMPLO B: FACTOR μ(y)
    # --------------------------------------------------------

    st.divider()
    st.subheader("Ejemplo B · Factor integrante μ(y)")

    st.write(
        "Resolver la siguiente ecuación diferencial:"
    )

    st.latex(
        r"dx+(x+2y)\,dy=0"
    )

    _mostrar_ejemplo_resuelto(
        "Desarrollo del ejemplo B",
        sp.Integer(1),
        x + 2 * y,
        "y",
    )

    # --------------------------------------------------------
    # SECCIÓN 5. EJERCICIO CON RETROALIMENTACIÓN
    # --------------------------------------------------------

    st.divider()
    titulo_seccion("E")

    mostrar_ejercicio_opcion_multiple(
        "factor_noexactas_ejercicio_1",
        (
            "Si (N_x−M_y)/M depende solamente de y, "
            "¿qué factor integrante puede calcularse?"
        ),
        [
            "μ(x)",
            "μ(y)",
            "La ecuación ya es exacta",
        ],
        "μ(y)",
        (
            "La respuesta correcta es μ(y), porque el cociente "
            "(N_x−M_y)/M depende exclusivamente de y y se integra "
            "respecto a esa variable."
        ),
    )

    # --------------------------------------------------------
    # SECCIÓN 6. CALCULADORA INTERACTIVA
    # --------------------------------------------------------

    st.divider()
    titulo_seccion("F")

    explicar_pizarra(
        "M(x,y)dx + N(x,y)dy = 0",
        "y dx + 2*x dy = 0",
    )

    texto = mostrar_pizarra_matematica(
        "factor_integrante_no_exactas_ecuacion",
        "factor_integrante_no_exactas",
        modulo="factor_no_exactas",
        ejemplos={
            "Ejemplo A: y dx + 2*x dy = 0":
                "y dx + 2*x dy = 0",
            "Ejemplo B: dx + (x+2*y)dy = 0":
                "dx + (x+2*y)dy = 0",
            "Ejemplo C: x*y dx + (x^2+y^2)dy = 0":
                "(x*y)dx + (x^2+y^2)dy = 0",
        },
        incluir_vista_previa=True,
    )

    mostrar_formula_ingresada(texto)

    # --------------------------------------------------------
    # SECCIÓN 7. CONDICIÓN INICIAL
    # --------------------------------------------------------

    st.markdown("### Condición inicial")

    usar_condicion = st.checkbox(
        "Utilizar condición inicial",
        key="factor_integrante_no_exactas_usar_ci",
    )

    col_x0, col_y0 = st.columns(2)

    x0 = col_x0.number_input(
        "Valor de x₀",
        value=1.0,
        key="factor_integrante_no_exactas_x0",
        disabled=not usar_condicion,
    )

    y0 = col_y0.number_input(
        "Valor de y₀",
        value=1.0,
        key="factor_integrante_no_exactas_y0",
        disabled=not usar_condicion,
    )

    # --------------------------------------------------------
    # SECCIÓN 9. ANALIZAR LA ECUACIÓN
    # --------------------------------------------------------

    if st.button(
        "Analizar y resolver ecuación",
        type="primary",
        key="factor_integrante_no_exactas_analizar",
    ):

        try:
            if not texto or not texto.strip():
                raise ValueError("Debes ingresar una ecuación diferencial.")

            M, N = extraer_mn(texto)

            resultado_x = analizar_ecuacion(M, N, "x")
            resultado_y = analizar_ecuacion(M, N, "y")

            st.session_state[
                "factor_integrante_no_exactas_resultado"
            ] = {
                "x": resultado_x,
                "y": resultado_y,
            }

        except Exception as error:

            st.session_state[
                "factor_integrante_no_exactas_resultado"
            ] = None

            st.error("No fue posible analizar la ecuación.")

            st.caption(str(error))

    # --------------------------------------------------------
    # SECCIÓN 10. PRESENTAR LOS RESULTADOS
    # --------------------------------------------------------

    resultado = st.session_state.get(
        "factor_integrante_no_exactas_resultado"
    )

    if resultado is None:
        return

    st.divider()
    titulo_seccion("G", "desarrollo de la ecuación ingresada")

    for clave, valor in resultado.items():

        st.subheader(f"Análisis del factor μ({clave})")

        st.latex(
            r"M(x,y)=" + sp.latex(valor["M"])
            + r",\qquad N(x,y)=" + sp.latex(valor["N"])
        )

        st.latex(
            r"M_y=" + sp.latex(valor["My"])
            + r",\qquad N_x=" + sp.latex(valor["Nx"])
        )

        if valor.get("exacta"):

            st.info(
                "La ecuación ingresada ya es exacta. "
                "No necesita factor integrante."
            )

        elif valor.get("factor") is None:

            st.warning(
                valor.get("razon")
                or "No se encontró un factor integrante para este criterio."
            )

        else:

            st.markdown("### Paso 1. Calcular el cociente")

            numerador = (
                valor["My"] - valor["Nx"]
                if clave == "x"
                else valor["Nx"] - valor["My"]
            )

            denominador = (
                valor["N"] if clave == "x" else valor["M"]
            )

            st.latex(
                r"\frac{"
                + sp.latex(numerador)
                + "}{"
                + sp.latex(denominador)
                + "}="
                + sp.latex(valor["cociente"])
            )

            st.markdown("### Paso 2. Integrar y obtener el factor")

            st.latex(
                r"\int "
                + sp.latex(valor["cociente"])
                + r"\,d"
                + clave
                + "="
                + sp.latex(valor["integral_factor"])
            )

            st.latex(
                r"\mu("
                + clave
                + ")="
                + sp.latex(valor["factor"])
            )

            st.markdown("### Paso 3. Transformar la ecuación")

            st.latex(
                r"\widetilde M="
                + sp.latex(valor["muM"])
                + r",\qquad \widetilde N="
                + sp.latex(valor["muN"])
            )

            st.markdown("### Paso 4. Verificar la exactitud")

            st.latex(
                r"\widetilde M_y="
                + sp.latex(valor["muMy"])
                + r",\qquad \widetilde N_x="
                + sp.latex(valor["muNx"])
            )

            if valor.get("verificacion") is not True:

                st.warning(
                    valor.get("razon")
                    or "No se confirmó la exactitud de la ecuación transformada."
                )

            else:

                st.success(
                    "La ecuación transformada es exacta: "
                    "las derivadas parciales coinciden."
                )

                try:

                    solucion = _resolver_potencial_factor(valor)

                    st.markdown(
                        "### Paso 5. Construir la función potencial"
                    )

                    st.latex(
                        r"F(x,y)="
                        + sp.latex(solucion["potencial"])
                    )

                    st.markdown("### Solución general")

                    st.latex(
                        sp.latex(solucion["solucion_general"])
                    )

                    # ----------------------------------------
                    # CONDICIÓN INICIAL
                    # ----------------------------------------

                    if usar_condicion:

                        st.markdown("### Aplicar la condición inicial")

                        try:

                            constante = calcular_constante_inicial(
                                solucion["potencial"],
                                x0,
                                y0,
                                (
                                    valor["M"],
                                    valor["N"],
                                    valor["factor"],
                                    valor["muM"],
                                    valor["muN"],
                                ),
                                factores_no_cero=(valor["factor"],),
                            )

                            st.latex(
                                r"C=F("
                                + sp.latex(sp.nsimplify(x0))
                                + ","
                                + sp.latex(sp.nsimplify(y0))
                                + ")="
                                + sp.latex(constante)
                            )

                            st.latex(
                                sp.latex(solucion["potencial"])
                                + "="
                                + sp.latex(constante)
                            )

                        except Exception as error:

                            st.warning(
                                "No fue posible aplicar la condición inicial: "
                                "el punto puede estar fuera del dominio de la "
                                "solución o algún factor se anula en ese punto. "
                                "Verifica los valores de x₀ e y₀."
                            )

                            st.caption(f"Detalle técnico: {error}")

                    # ----------------------------------------
                    # GRÁFICA DE CURVAS DE NIVEL
                    # ----------------------------------------

                    st.markdown("### Gráfica de la solución")

                    potencial = solucion["potencial"]

                    x_min = (
                        0.1
                        if potencial.has(sp.sqrt(x), sp.log(x))
                        else -6
                    )

                    y_min = (
                        0.1
                        if potencial.has(sp.sqrt(y), sp.log(y))
                        else -6
                    )

                    figura = crear_curvas_nivel_metodo(
                        potencial,
                        x_min=x_min,
                        x_max=6,
                        y_min=y_min,
                        y_max=6,
                        titulo="Curvas de nivel después del factor integrante",
                    )

                    mostrar_grafica_metodo(
                        figura,
                        (
                            "Cada curva representa una solución "
                            "de la ecuación transformada."
                        ),
                    )

                except Exception as error:

                    st.error(
                        "La ecuación transformada fue verificada, "
                        "pero no se pudo construir o mostrar su solución."
                    )

                    st.caption(str(error))

        # ----------------------------------------------------
        # TABLA RESUMEN
        # ----------------------------------------------------

        st.markdown("#### Resumen del análisis")

        st.table({
            "Operación": [
                "Derivada M_y",
                "Derivada N_x",
                "Cociente",
                "Factor integrante",
                "Verificación",
            ],
            "Resultado": [
                sp.sstr(valor["My"]),
                sp.sstr(valor["Nx"]),
                sp.sstr(valor.get("cociente", "No aplicable")),
                sp.sstr(valor.get("factor", "No encontrado")),
                (
                    "Exacta"
                    if valor.get("verificacion") is True
                    else "No confirmada"
                ),
            ],
            "Explicación": [
                "Derivada parcial de M respecto a y.",
                "Derivada parcial de N respecto a x.",
                "Debe depender únicamente de la variable elegida.",
                "Exponencial de la integral del cociente.",
                "Se comparan las derivadas parciales transformadas.",
            ],
        })


# ============================================================
# 11. ALIAS PARA LA NAVEGACIÓN DEL PROYECTO
# ============================================================

render_semana7_factor_integrante = render_factor_integrante_no_exactas
