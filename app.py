"""
VanessaEDO · punto de entrada de la aplicación.

Este archivo solo arma el menú y la navegación. Cada página vive en
su propio módulo:

    src/metodos/ecuaciones_*.py         Métodos de resolución (interfaz)
    src/metodos/<motor>.py              Métodos de resolución (lógica)
    src/ui/pagina_lotka_volterra.py     Modelo Lotka-Volterra (interfaz)
    src/modelos/lotka_volterra.py       Modelo Lotka-Volterra (lógica)
    src/ui/modulo_sympy.py              Módulo SymPy
    src/ui/modulo_numpy.py              Módulo NumPy
    src/ui/ayuda.py                     Ayuda
    src/ui/manual_usuario.py            Manual de usuario
    src/ui/acerca.py                    Acerca del proyecto

La página de Inicio sigue aquí.
"""

import textwrap

import matplotlib

matplotlib.use("Agg")

import streamlit as st
import sympy as sp

from src.metodos.ecuaciones_exactas import render_ecuaciones_exactas
from src.metodos.ecuaciones_lineales import render_ecuaciones_lineales
from src.metodos.ecuaciones_no_exactas import render_ecuaciones_no_exactas
from src.metodos.ecuaciones_separables import render_ecuaciones_separables
from src.metodos.factor_integrante import render_factor_integrante
from src.metodos.factor_integrante_no_exactas import render_factor_integrante_no_exactas
from src.metodos.variables_separables import resolver_separable
from src.ui.acerca import render_acerca
from src.ui.ayuda import render_ayuda
from src.ui.manual_usuario import render_manual_usuario
from src.ui.menu import render_menu
from src.ui.componentes import CONFIG_GRAFICA
from src.ui.estilos import obtener_estilos
from src.ui.introduccion import render_introduccion
from src.ui.graficas import crear_campo_pendientes
from src.ui.modulo_numpy import render_modulo_numpy
from src.ui.modulo_sympy import render_modulo_sympy
from src.ui.pagina_lotka_volterra import render_lotka_volterra


st.set_page_config(
    page_title="VANESSAEDO",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(obtener_estilos(), unsafe_allow_html=True)

def inicializar_estado():
    valores = {
        "pagina": "INICIO",
        "ecuacion_separable": "",
        "ecuacion_lineal": "",
        "ecuacion_exacta": "",
        "ecuacion_no_exacta": "",
        "separable_resultado": None,
        "separable_entrada_resuelta": None,
        "lineal_resultado": None,
        "exacta_resultado": None,
        "no_exacta_resultado": None,
        "numpy_formula": "2*exp(3*x)",
        "numpy_resultado": None,
        "sympy_formula": "x^2 + 3*x + 2",
        "sympy_resultado": None,
    }
    for clave, valor in valores.items():
        st.session_state.setdefault(clave, valor)

    # Permite abrir una página directamente con un enlace, por ejemplo
    # http://localhost:8501/?pagina=lotka (solo al cargar la aplicación).
    if "enlace_aplicado" not in st.session_state:
        st.session_state["enlace_aplicado"] = True
        destino = PAGINAS_POR_ENLACE.get(
            str(st.query_params.get("pagina", "")).lower()
        )
        if destino:
            st.session_state["pagina"] = destino


PAGINAS_POR_ENLACE = {
    "inicio": "INICIO",
    "introduccion": "INTRODUCCION",
    "separables": "Ecuaciones de variables separables",
    "lineales": "Ecuaciones lineales de primer orden",
    "factor": "Factor integrante",
    "exactas": "Ecuaciones exactas",
    "no_exactas": "Ecuaciones no exactas",
    "factor_no_exactas": "Factor integrante en ecuaciones no exactas",
    "lotka": "MODELO LOTKA–VOLTERRA",
    "sympy": "Variables con SymPy",
    "numpy": "Pruebas numéricas con NumPy",
    "ayuda": "AYUDA",
    "manual": "MANUAL",
    "acerca": "ACERCA",
    "imagen": "IMAGEN",
}


def render_sidebar():
    render_menu()


def render_inicio():
    st.html(
        textwrap.dedent("""
        <section class="inicio-hero">
            <div class="inicio-hero-copy">
                <div class="inicio-kicker">MATEMÁTICA INTERACTIVA</div>

                <div class="inicio-brand">
                    <span>VANESSA</span><strong>EDO</strong>
                </div>

                <h2>
                    Sistema Interactivo de Ecuaciones Diferenciales
                </h2>

                <div class="inicio-welcome-line">
                    Bienvenido a VANESSAEDO
                </div>

                <p>
                    Una plataforma educativa para aprender, resolver y explorar
                    ecuaciones diferenciales. Ingresa fórmulas, observa soluciones
                    paso a paso, utiliza una pizarra matemática y explora cada
                    método con su propia representación gráfica.
                </p>

                <div class="inicio-badge">
                    Python + SymPy + NumPy + Plotly
                </div>
            </div>

            <div class="inicio-hero-visual">
                <div class="visual-equation">y' = f(x,y)</div>
                <div class="visual-orbit orbit-one"></div>
                <div class="visual-orbit orbit-two"></div>
                <div class="visual-node node-top">f(x)</div>
                <div class="visual-node node-bottom">y(x)</div>
                <div class="visual-arrow">↗</div>
                <p>
                    Una ecuación, un procedimiento,<br>
                    una gráfica propia.
                </p>
            </div>
        </section>
        """),
    )

    st.markdown(
        '<div class="inicio-section-title">Explora VANESSAEDO</div>',
        unsafe_allow_html=True,
    )

    capacidades = [
        (
            "ƒx",
            "Métodos de resolución",
            "Seis métodos con fórmulas, ejemplos y solución paso a paso.",
        ),
        (
            "✎",
            "Pizarra matemática",
            "Escribe o pega cualquier ecuación y obtén su procedimiento.",
        ),
        (
            "✥",
            "Modelo Lotka-Volterra",
            "Escribe el sistema, obtén su análisis paso a paso y simula las poblaciones.",
        ),
        (
            "∫",
            "Módulo SymPy",
            "El cálculo simbólico que resuelve y verifica cada ecuación.",
        ),
        (
            "▥",
            "Módulo NumPy",
            "Tablas, gráficas, simulación y validación numérica.",
        ),
        (
            "?",
            "Ayuda y manual de usuario",
            "Cómo usar cada módulo y escribir las ecuaciones.",
        ),
    ]

    tarjetas = st.columns(3, gap="medium")

    for indice, (icono, titulo, descripcion) in enumerate(capacidades):
        with tarjetas[indice % 3]:
            contenido_tarjeta = textwrap.dedent(f"""
            <div class="inicio-card">
                <div class="inicio-card-icon">{icono}</div>

                <div class="inicio-card-content">
                    <h3>{titulo}</h3>
                    <p>{descripcion}</p>
                </div>
            </div>
            """)

            st.html(contenido_tarjeta)

    st.markdown(
        '<div class="inicio-section-title">Una primera idea</div>',
        unsafe_allow_html=True,
    )

    bienvenida, grafica = st.columns(
        [1.05, 0.95],
        gap="large",
    )

    # Crecimiento exponencial: dy/dx = k·y con k = 1/2 e y(0) = 1.
    # La solución se calcula con el motor de variables separables.
    try:
        ejemplo = resolver_separable("dy/dx = y/2", True, 0, 1)
        solucion_latex = sp.latex(ejemplo["solucion_particular"].rhs)
    except Exception:
        ejemplo = None
        solucion_latex = r"e^{x/2}"

    with bienvenida:
        with st.container(border=True):
            st.markdown("### Crecimiento exponencial")
            st.write(
                "Una **ecuación diferencial** relaciona una función con su "
                "derivada, es decir, con la rapidez con que cambia. En el "
                "crecimiento exponencial, una cantidad crece más rápido "
                "cuanto más grande es."
            )

            st.markdown("**La ecuación**")
            st.latex(r"\frac{dy}{dx}=k\,y")
            st.caption(
                "y es la cantidad (por ejemplo, una población), x el tiempo "
                "y k la tasa de crecimiento."
            )

            st.markdown("**Cómo se resuelve (variables separables)**")
            st.markdown("1. Se separan las variables:")
            st.latex(r"\frac{dy}{y}=k\,dx")
            st.markdown("2. Se integran ambos lados:")
            st.latex(r"\ln|y|=kx+C")
            st.markdown("3. Se despeja y:")
            st.latex(r"y=C_1\,e^{kx}")

            st.markdown(
                "**Solución con k = 1/2 y condición inicial y(0) = 1**, "
                "calculada por SymPy:"
            )
            st.latex(r"\boxed{\,y(x)=" + solucion_latex + r"\,}")

        st.caption(
            "Ejemplos reales: crecimiento de una población con recursos "
            "ilimitados, interés compuesto continuo, reproducción de bacterias."
        )

    with grafica:
        st.markdown(
            '<div class="inicio-graph-title">'
            "Campo de pendientes de dy/dx = y/2 y solución con y(0) = 1"
            "</div>",
            unsafe_allow_html=True,
        )

        if ejemplo is None:
            st.info("No fue posible calcular el ejemplo.")
        else:
            try:
                figura = crear_campo_pendientes(
                    ejemplo["expresion"],
                    ejemplo["solucion_particular"],
                    punto_inicial=(0.0, 1.0),
                    x_min=-4,
                    x_max=4,
                    y_min=-1,
                    y_max=6,
                )

                # El título ya está encima de la gráfica; el interno se
                # cortaba y se superponía con la barra de herramientas.
                figura.update_layout(title=None, margin=dict(t=30))

                st.plotly_chart(
                    figura,
                    width="stretch",
                    config=CONFIG_GRAFICA,
                )

                st.caption(
                    "Cada flecha indica la pendiente y/2 en ese punto: donde "
                    "y es mayor, la flecha es más inclinada. La curva parte de "
                    "(0, 1) y sigue las flechas: crece cada vez más rápido."
                )

            except Exception as error:
                st.info("No fue posible dibujar la gráfica del ejemplo.")
                st.caption(str(error))


def render_separables():
    render_ecuaciones_separables()


def render_lineales():
    """Muestra el módulo de ecuaciones lineales de primer orden."""
    render_ecuaciones_lineales()


def render_factor_integrante_pagina():
    """Muestra el módulo de factor integrante."""
    render_factor_integrante()


def render_exactas():
    """Muestra el módulo de ecuaciones exactas."""
    render_ecuaciones_exactas()


def render_no_exactas():
    """Muestra el módulo de ecuaciones no exactas."""
    render_ecuaciones_no_exactas()


def render_factor_integrante_no_exactas_pagina():
    """Muestra el módulo de factor integrante para ecuaciones no exactas."""
    render_factor_integrante_no_exactas()


def render_sympy():
    render_modulo_sympy()


def render_numpy():
    render_modulo_numpy()


def main():
    inicializar_estado()
    render_sidebar()

    pagina = st.session_state["pagina"]

    if pagina == "INICIO":
        render_inicio()

    elif pagina == "INTRODUCCION":
        render_introduccion()

    elif pagina == "Ecuaciones de variables separables":
        render_separables()

    elif pagina == "Ecuaciones lineales de primer orden":
        render_lineales()

    elif pagina == "Factor integrante":
        render_factor_integrante_pagina()

    elif pagina == "Ecuaciones exactas":
        render_exactas()

    elif pagina == "Ecuaciones no exactas":
        render_no_exactas()

    elif pagina == "Factor integrante en ecuaciones no exactas":
        render_factor_integrante_no_exactas_pagina()

    elif pagina == "Variables con SymPy":
        render_sympy()

    elif pagina == "Pruebas numéricas con NumPy":
        render_numpy()

    elif pagina == "MODELO LOTKA–VOLTERRA":
        render_lotka_volterra()

    elif pagina == "AYUDA":
        render_ayuda()

    elif pagina == "MANUAL":
        render_manual_usuario()

    elif pagina == "ACERCA":
        render_acerca()

    elif pagina == "IMAGEN":
        # Importación diferida: OpenCV y Tesseract solo se cargan aquí.
        from src.ui.pagina_ocr import render_ocr
        render_ocr()

    else:
        st.warning("La página seleccionada no está disponible.")



if __name__ == "__main__":
    main()
