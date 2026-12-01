
import streamlit as st
import sympy as sp

from src.core.condiciones_iniciales import calcular_constante_inicial
from src.core.parser import x, y
from src.metodos.no_exactas import construir_potencial, resolver_no_exacta
from src.ui.ejercicios import mostrar_ejercicio_opcion_multiple
from src.ui.graficas_metodos import (
    crear_curvas_nivel_metodo,
    mostrar_grafica_metodo,
)
from src.ui.contenido_metodos import NO_EXACTAS
from src.ui.didactica import (
    explicar_pizarra,
    mostrar_guia_metodo,
    titulo_seccion,
)
from src.ui.ejemplos_metodos import mostrar_ejemplo_no_exacta
from src.ui.pizarra import (
    mostrar_teclado_matematico,
    mostrar_formula_ingresada,
    mostrar_vista_previa_matematica,
)


def render_ecuaciones_no_exactas():

    st.title("Ecuaciones no exactas")

    mostrar_guia_metodo(NO_EXACTAS)

    # ==========================================================
    # D. EJEMPLO RESUELTO (calculado con el motor)
    # ==========================================================

    titulo_seccion("D")

    mostrar_ejemplo_no_exacta(
        "y dx + 2*x dy = 0",
        r"y\,dx+2x\,dy=0",
    )

    # ==========================================================
    # 7. EJERCICIO CON RETROALIMENTACIÓN
    # ==========================================================

    titulo_seccion("E")

    mostrar_ejercicio_opcion_multiple(
        "noexactas_ejercicio_1",
        "En y dx + 2x dy = 0, ¿qué concluyen las derivadas parciales?",
        [
            "Es exacta porque M_y=N_x",
            "No es exacta porque M_y=1 y N_x=2",
            "Es exacta porque M_y=2 y N_x=1",
        ],
        "No es exacta porque M_y=1 y N_x=2",
        (
            "Se identifica M=y y N=2x. Por tanto, M_y=1 y N_x=2. "
            "Como las derivadas parciales son diferentes, la ecuación "
            "no es exacta."
        ),
    )

    st.subheader("Práctica adicional")

    st.write(
        "Calcula M_y y N_x para la siguiente ecuación y decide "
        "si es exacta o no:"
    )

    st.latex(
        r"(x+y)\,dx+x\,dy=0"
    )

    st.write("Pista: identifica M=x+y y N=x.")

    st.latex(
        r"M_y=1,\qquad N_x=1"
    )

    st.success(
        "La ecuación sí es exacta porque M_y=N_x."
    )

    # ==========================================================
    # 8. CALCULADORA INTERACTIVA
    # ==========================================================

    st.divider()

    titulo_seccion("F")

    explicar_pizarra(
        "M(x,y)dx + N(x,y)dy = 0",
        "y dx + 2*x dy = 0",
    )

    ejemplos_no_exactas = {
        "Factor integrante dependiente de x": (
            "y*dx + 2*x*dy = 0"
        ),
        "Otro ejemplo dependiente de x": (
            "(x+y)dx + 2*x*dy = 0"
        ),
        "Factor integrante dependiente de y": (
            "x*y*dx + (x**2+y**2)*dy = 0"
        ),
    }

    def limpiar_resultado_no_exactas():
        st.session_state["ecuaciones_no_exactas_resultado"] = None
        st.session_state["ecuaciones_no_exactas_texto"] = None
        st.session_state["ecuaciones_no_exactas_error"] = None

    def cargar_ejemplo_no_exactas():
        nombre = st.session_state.get(
            "ecuaciones_no_exactas_ejemplo"
        )

        if nombre in ejemplos_no_exactas:
            st.session_state["ecuaciones_no_exactas_ecuacion"] = (
                ejemplos_no_exactas[nombre]
            )

            limpiar_resultado_no_exactas()

    if "ecuaciones_no_exactas_ecuacion" not in st.session_state:
        st.session_state["ecuaciones_no_exactas_ecuacion"] = ""

    if "ecuaciones_no_exactas_ejemplo" not in st.session_state:
        st.session_state["ecuaciones_no_exactas_ejemplo"] = (
            "Seleccionar un ejemplo"
        )

    if "ecuaciones_no_exactas_resultado" not in st.session_state:
        st.session_state["ecuaciones_no_exactas_resultado"] = None

    if "ecuaciones_no_exactas_texto" not in st.session_state:
        st.session_state["ecuaciones_no_exactas_texto"] = None

    if "ecuaciones_no_exactas_error" not in st.session_state:
        st.session_state["ecuaciones_no_exactas_error"] = None

    st.text_area(
        "Escribe o pega tu ecuación diferencial:",
        key="ecuaciones_no_exactas_ecuacion",
        height=110,
        placeholder="Ejemplo: y*dx + 2*x*dy = 0",
        on_change=limpiar_resultado_no_exactas,
    )

    # Ejemplos orientativos, justo debajo del campo de escritura.
    st.selectbox(
        "Ejemplos orientativos (seleccionar carga la ecuación):",
        options=[
            "Seleccionar un ejemplo"
        ] + list(ejemplos_no_exactas.keys()),
        key="ecuaciones_no_exactas_ejemplo",
        on_change=cargar_ejemplo_no_exactas,
    )

    with st.expander("Teclado matemático", expanded=False):
        mostrar_teclado_matematico("ecuaciones_no_exactas_ecuacion", "no_exacta_pagina")

    texto = st.session_state["ecuaciones_no_exactas_ecuacion"]

    if texto.strip():
        mostrar_vista_previa_matematica(texto, "no_exactas")
    else:
        st.info("Completa la ecuación para visualizarla.")

    if texto.strip():
        mostrar_formula_ingresada(texto)
    else:
        st.caption("Aún no se ha ingresado una ecuación.")

    st.subheader("Condición inicial")

    usar_ci = st.checkbox(
        "Utilizar condición inicial si se obtiene una solución",
        key="ecuaciones_no_exactas_usar_ci",
    )

    col_x0, col_y0 = st.columns(2)

    with col_x0:
        x0 = st.number_input(
            "Valor de x₀",
            value=1.0,
            key="ecuaciones_no_exactas_x0",
            disabled=not usar_ci,
        )

    with col_y0:
        y0 = st.number_input(
            "Valor de y(x₀)",
            value=1.0,
            key="ecuaciones_no_exactas_y0",
            disabled=not usar_ci,
        )

    if st.button(
        "Analizar y resolver ecuación",
        type="primary",
        key="ecuaciones_no_exactas_resolver",
        use_container_width=True,
    ):

        if not texto.strip():
            st.warning(
                "Primero escribe o selecciona una ecuación."
            )

        else:
            try:
                resultado_nuevo = resolver_no_exacta(texto)

                st.session_state[
                    "ecuaciones_no_exactas_resultado"
                ] = resultado_nuevo

                st.session_state[
                    "ecuaciones_no_exactas_texto"
                ] = texto

                st.session_state[
                    "ecuaciones_no_exactas_error"
                ] = None

            except Exception as error:
                st.session_state[
                    "ecuaciones_no_exactas_resultado"
                ] = None

                st.session_state[
                    "ecuaciones_no_exactas_texto"
                ] = None

                st.session_state[
                    "ecuaciones_no_exactas_error"
                ] = str(error)

    # ==========================================================
    # 9. RESULTADO Y ANÁLISIS DINÁMICO
    # ==========================================================

    error = st.session_state.get(
        "ecuaciones_no_exactas_error"
    )

    if error:
        st.error(
            "No fue posible analizar la ecuación ingresada."
        )
        st.caption(error)

    resultado = st.session_state.get(
        "ecuaciones_no_exactas_resultado"
    )

    if resultado is None:
        return

    st.divider()

    titulo_seccion("G", "análisis paso a paso con SymPy")

    st.markdown("### Paso 1. Identificar M(x,y) y N(x,y)")

    st.write(
        "Se identifican los coeficientes que acompañan a dx y dy."
    )

    st.latex(
        r"M(x,y)=" + sp.latex(resultado["M"])
    )

    st.latex(
        r"N(x,y)=" + sp.latex(resultado["N"])
    )

    st.markdown("### Paso 2. Calcular las derivadas parciales")

    st.write(
        "Calculamos las derivadas parciales y las comparamos."
    )

    st.latex(
        r"M_y=\frac{\partial M}{\partial y}="
        + sp.latex(resultado["My"])
    )

    st.latex(
        r"N_x=\frac{\partial N}{\partial x}="
        + sp.latex(resultado["Nx"])
    )

    st.latex(
        r"M_y-N_x="
        + sp.latex(resultado["diferencia"])
    )

    st.markdown("### Paso 3. Clasificar la ecuación")

    if sp.simplify(resultado["diferencia"]) == 0:

        st.warning(
            "La ecuación ingresada cumple M_y=N_x. Por lo tanto, "
            "es exacta y no corresponde al método de ecuaciones no exactas."
        )

        st.info(
            "Puedes resolverla utilizando el módulo de ecuaciones exactas."
        )

        return

    st.success(
        "La ecuación es no exacta porque M_y es diferente de N_x."
    )

    st.write(
        "No se puede integrar directamente mediante el método "
        "de función potencial. Ahora investigamos si existe un "
        "factor integrante sencillo."
    )

    # ==========================================================
    # 10. TABLA DE COMPROBACIÓN
    # ==========================================================

    st.subheader("Tabla de comprobación")

    st.table(
        {
            "Número de paso": [
                1,
                1,
                2,
                2,
                3,
            ],
            "Operación": [
                "Identificar coeficiente de dx",
                "Identificar coeficiente de dy",
                "Calcular derivada respecto de y",
                "Calcular derivada respecto de x",
                "Restar y comparar con cero",
            ],
            "Resultado": [
                sp.sstr(resultado["M"]),
                sp.sstr(resultado["N"]),
                sp.sstr(resultado["My"]),
                sp.sstr(resultado["Nx"]),
                sp.sstr(resultado["diferencia"]),
            ],
            "Explicación": [
                "Define M(x,y).",
                "Define N(x,y).",
                "M_y mide el cambio de M respecto de y.",
                "N_x mide el cambio de N respecto de x.",
                "Una diferencia no nula confirma que no es exacta.",
            ],
        }
    )

    # ==========================================================
    # 11. FACTOR INTEGRANTE ENCONTRADO
    # ==========================================================

    if resultado.get("factor_integrante") is None:

        st.warning(
            "No se encontró un factor integrante sencillo μ(x) o μ(y) "
            "mediante las fórmulas utilizadas. Esto no demuestra que "
            "no exista otro tipo de factor integrante. No se presenta "
            "una solución que no haya podido verificarse."
        )

        return

    st.header("Factor integrante encontrado")

    mu = resultado["factor_integrante"]

    tipo_factor = resultado.get(
        "tipo_factor",
        r"\mu",
    )

    st.latex(
        tipo_factor + "=" + sp.latex(mu)
    )

    st.write(
        "Este factor permite transformar la ecuación original "
        "en una ecuación exacta."
    )

    # ==========================================================
    # 12. TRANSFORMAR LA ECUACIÓN
    # ==========================================================

    M_t = sp.simplify(
        resultado["M"] * mu
    )

    N_t = sp.simplify(
        resultado["N"] * mu
    )

    st.markdown("### Paso 4. Multiplicar M y N por el factor integrante")

    st.latex(
        r"\widetilde M="
        + sp.latex(M_t)
    )

    st.latex(
        r"\widetilde N="
        + sp.latex(N_t)
    )

    st.latex(
        r"\widetilde M\,dx+\widetilde N\,dy=0"
    )

    # ==========================================================
    # 13. COMPROBAR LA NUEVA ECUACIÓN
    # ==========================================================

    st.markdown("### Paso 5. Comprobar la nueva condición de exactitud")

    My_t = sp.simplify(
        sp.diff(M_t, y)
    )

    Nx_t = sp.simplify(
        sp.diff(N_t, x)
    )

    st.latex(
        r"\widetilde M_y="
        + sp.latex(My_t)
    )

    st.latex(
        r"\widetilde N_x="
        + sp.latex(Nx_t)
    )

    if sp.simplify(My_t - Nx_t) != 0:

        st.error(
            "El factor calculado no produjo una ecuación exacta "
            "al comprobar las derivadas parciales. No se continuará "
            "con la construcción del potencial."
        )

        return

    st.success(
        "La ecuación transformada es exacta porque "
        "M̃_y = Ñ_x."
    )

    # ==========================================================
    # 14. CONSTRUIR LA FUNCIÓN POTENCIAL
    # ==========================================================

    st.markdown("### Paso 6. Construir la función potencial")

    try:
        solucion = construir_potencial(M_t, N_t)

        st.latex(
            r"F(x,y)="
            + sp.latex(solucion["potencial"])
        )

        st.markdown("### Solución general")

        st.latex(
            sp.latex(solucion["solucion_general"])
        )

        if not solucion.get("potencial_verificado"):

            st.warning(
                "El motor no confirmó la función potencial. "
                "Revisa el resultado antes de utilizarlo."
            )

            return

        st.success(
            "La función potencial fue verificada mediante "
            "sus derivadas parciales."
        )

        # ======================================================
        # 15. CONDICIÓN INICIAL
        # ======================================================

        if usar_ci:

            st.markdown("### Paso 7. Aplicar la condición inicial")

            try:
                constante = calcular_constante_inicial(
                    solucion["potencial"],
                    x0,
                    y0,
                    (
                        resultado["M"],
                        resultado["N"],
                        mu,
                        M_t,
                        N_t,
                    ),
                    factores_no_cero=(mu,),
                )

            except ValueError as error_ci:

                st.warning(
                    "No se puede aplicar la condición inicial "
                    f"en ese punto: {error_ci}"
                )

            else:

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

        # ======================================================
        # 16. VERIFICACIÓN FINAL
        # ======================================================

        st.header("Verificación final")

        st.write(
            "Comprobamos que las derivadas parciales de la función "
            "potencial recuperan los nuevos coeficientes."
        )

        st.latex(
            r"\frac{\partial F}{\partial x}="
            + sp.latex(
                sp.diff(solucion["potencial"], x)
            )
        )

        st.latex(
            r"\frac{\partial F}{\partial y}="
            + sp.latex(
                sp.diff(solucion["potencial"], y)
            )
        )

        st.success(
            "La ecuación transformada cumple la condición de exactitud "
            "y la función potencial fue verificada."
        )

        # ======================================================
        # 17. GRÁFICA DE LA SOLUCIÓN
        # ======================================================

        st.header("Representación gráfica")

        potencial = solucion["potencial"]

        x_min = (
            0.1
            if potencial.has(sp.sqrt(x), sp.log(x))
            else -5
        )

        y_min = (
            0.1
            if potencial.has(sp.sqrt(y), sp.log(y))
            else -5
        )

        figura = crear_curvas_nivel_metodo(
            potencial,
            x_min=x_min,
            x_max=5,
            y_min=y_min,
            y_max=5,
            titulo="Curvas de nivel después del factor integrante",
        )

        mostrar_grafica_metodo(
            figura,
            "Cada curva representa una solución de la ecuación transformada.",
        )

    except Exception as error:
        st.warning(
            "Se encontró un factor integrante, pero no fue posible "
            "completar la resolución de la ecuación transformada."
        )

        st.caption(str(error))


render_no_exactas = render_ecuaciones_no_exactas
