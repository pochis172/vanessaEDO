"""
Acerca del proyecto: identidad, objetivos, tecnologías, módulos,
modelo matemático, alcance y cronograma.

Solo usa información que ya existe en el proyecto (README, cronograma
del curso y los propios módulos).
"""

import streamlit as st


def _tarjeta(titulo, texto, icono=""):
    with st.container(border=True):
        st.markdown(f"**{icono} {titulo}**" if icono else f"**{titulo}**")
        st.write(texto)


MODULOS = [
    ("Introducción",
     "Conceptos de ecuaciones diferenciales con ejemplos calculados por SymPy "
     "y el ejemplo ilustrado dy/dx = 2x con tabla y gráfica."),
    ("1. Variables separables",
     "Resuelve dy/dx = f(x)·g(y) separando variables e integrando, con tipos de "
     "ecuaciones, procedimiento explicado e interpretación de la gráfica."),
    ("2. Lineales de primer orden",
     "Lleva la ecuación a y' + P(x)y = Q(x), identifica P y Q y la resuelve."),
    ("3. Factor integrante",
     "Calcula μ(x) = e^(∫P(x)dx) y obtiene la solución de la ecuación lineal."),
    ("4. Ecuaciones exactas",
     "Comprueba M_y = N_x y construye la función potencial F(x, y) = C."),
    ("5. Ecuaciones no exactas",
     "Detecta M_y ≠ N_x y analiza si existe un factor integrante sencillo."),
    ("6. Factor integrante para no exactas",
     "Calcula μ(x) o μ(y), verifica la exactitud y resuelve la ecuación."),
    ("Modelo Lotka-Volterra",
     "Analiza paso a paso las ecuaciones escritas por el estudiante, simula "
     "la interacción depredador-presa y explica cada gráfica con los datos."),
    ("Módulo SymPy",
     "Explica el cálculo simbólico e incluye una calculadora con desarrollo "
     "paso a paso."),
    ("Módulo NumPy",
     "Explica el cálculo numérico e incluye una calculadora de funciones, "
     "datos y vectores."),
    ("Ecuación desde imagen (OCR)",
     "Reconoce una ecuación en una fotografía con Tesseract, indica a qué "
     "método corresponde y la abre en ese módulo."),
    ("Ayuda y Manual de usuario",
     "Describen cada módulo y explican cómo usar el programa."),
]


def render_acerca():
    st.title("Acerca del proyecto")

    # ---------------- Identidad ----------------
    st.html(
        """
        <div style="padding: 28px 32px; border-radius: 16px;
                    background: linear-gradient(135deg, #F4ECFA 0%, #FFFFFF 100%);
                    border: 1px solid #E3D6F0; text-align: center;">
            <div style="font-size: 40px; font-weight: 900; letter-spacing: 2px;
                        color: #3B1D5A;">
                VANESSA<span style="color: #7B4AA3;">EDO</span>
            </div>
            <div style="margin-top: 6px; font-size: 21px; color: #4A2470;">
                Herramienta educativa para el estudio de las ecuaciones
                diferenciales
            </div>
        </div>
        """
    )

    # ---------------- Descripción ----------------
    st.header("Descripción")
    st.write(
        "VanessaEDO es una aplicación desarrollada en Python que integra "
        "herramientas de **cálculo simbólico** (SymPy) y de **análisis "
        "numérico** (NumPy) para facilitar el aprendizaje y la resolución de "
        "ecuaciones diferenciales ordinarias de primer orden. Muestra cada "
        "procedimiento paso a paso, verifica los resultados y los aplica a un "
        "modelo matemático real."
    )

    # ---------------- Objetivos ----------------
    st.header("Objetivos")

    col_general, col_especificos = st.columns([1, 1.4], gap="large")

    with col_general:
        _tarjeta(
            "Objetivo general",
            "Desarrollar un programa que resuelva ecuaciones diferenciales de "
            "primer orden por los métodos del curso, explique el procedimiento "
            "y valide los resultados numéricamente, usando obligatoriamente "
            "Python, SymPy y NumPy.",
            "🎯",
        )

    with col_especificos:
        with st.container(border=True):
            st.markdown("**📋 Objetivos específicos**")
            st.markdown(
                "1. Implementar los métodos de resolución de ecuaciones "
                "diferenciales del curso.\n"
                "2. Aplicar SymPy para los cálculos simbólicos.\n"
                "3. Utilizar NumPy para el análisis numérico.\n"
                "4. Generar tablas y gráficas de las soluciones.\n"
                "5. Simular un modelo matemático (Lotka-Volterra).\n"
                "6. Facilitar el aprendizaje mediante procedimientos "
                "explicados paso a paso."
            )

    # ---------------- Tecnologías ----------------
    st.header("Tecnologías utilizadas")

    tecnologias = [
        ("Python", "Lenguaje de todo el programa.", "🐍"),
        ("SymPy (obligatoria)", "Cálculo simbólico: derivadas, integrales, "
         "ecuaciones diferenciales y verificación.", "∫"),
        ("NumPy (obligatoria)", "Cálculo numérico: arreglos, evaluación, "
         "tablas y simulación RK4.", "🔢"),
        ("Streamlit", "Interfaz web interactiva.", "🖥️"),
        ("Matplotlib y Plotly", "Gráficas de soluciones, campos y del modelo.", "📈"),
        ("Pandas", "Tablas de resultados y descarga en CSV.", "📊"),
        ("OpenCV y Tesseract OCR", "Procesamiento de imágenes y "
         "reconocimiento de ecuaciones en fotografías.", "📷"),
    ]

    columnas = st.columns(3)
    for indice, (nombre, texto, icono) in enumerate(tecnologias):
        with columnas[indice % 3]:
            _tarjeta(nombre, texto, icono)

    st.caption(
        "SciPy no se utiliza: la simulación del modelo usa el método de "
        "Runge-Kutta de cuarto orden implementado con NumPy, y su precisión "
        "se valida en el módulo NumPy."
    )

    # ---------------- Módulos ----------------
    st.header("Módulos disponibles")

    columnas = st.columns(2)
    for indice, (nombre, texto) in enumerate(MODULOS):
        with columnas[indice % 2]:
            _tarjeta(nombre, texto)

    # ---------------- Modelo matemático ----------------
    st.header("Modelo matemático destacado: Lotka-Volterra")

    col_texto, col_formula = st.columns([1.3, 1], gap="large")
    with col_texto:
        st.write(
            "El proyecto aplica las ecuaciones diferenciales al modelo "
            "depredador-presa de Lotka-Volterra: un sistema de dos ecuaciones "
            "que describe cómo cambian una población de presas y una de "
            "depredadores. El módulo calcula los equilibrios con SymPy, "
            "simula el sistema con Runge-Kutta de cuarto orden y explica "
            "cada gráfica a partir de los resultados de la simulación."
        )
    with col_formula:
        with st.container(border=True):
            st.latex(r"\frac{dx}{dt}=\alpha x-\beta xy")
            st.latex(r"\frac{dy}{dt}=\delta xy-\gamma y")

    # ---------------- Alcance ----------------
    st.header("Alcance del proyecto")

    col_permite, col_limites = st.columns(2, gap="large")

    with col_permite:
        with st.container(border=True):
            st.markdown("**✅ La aplicación permite**")
            st.markdown(
                "- Resolver ecuaciones de primer orden por seis métodos, "
                "con el procedimiento paso a paso.\n"
                "- Aplicar condiciones iniciales y verificar las soluciones.\n"
                "- Obtener tablas de valores y gráficas.\n"
                "- Simular y analizar el modelo Lotka-Volterra.\n"
                "- Practicar con ejercicios y una calculadora simbólica y "
                "numérica."
            )

    with col_limites:
        with st.container(border=True):
            st.markdown("**⚠️ Limitaciones**")
            st.markdown(
                "- Trabaja con ecuaciones de primer orden en las variables "
                "x e y.\n"
                "- Algunas integrales no tienen solución en funciones "
                "elementales; en ese caso el programa lo indica.\n"
                "- Los factores integrantes que calcula dependen solo de x "
                "o solo de y.\n"
                "- La simulación del modelo es numérica (aproximada) y el "
                "modelo supone un ambiente sin otros factores."
            )

    # ---------------- Cronograma ----------------
    st.header("Entregas del cronograma")
    st.table({
        "Entrega": [
            "Informe N.º 1", "Video N.º 1", "Informe N.º 2",
            "Video N.º 2", "Informe final", "Video final",
        ],
        "Fecha": [
            "6 de septiembre de 2026", "7 al 15 de septiembre",
            "8 de octubre de 2026", "9 al 19 de octubre",
            "29 de noviembre de 2026", "30 de noviembre al 9 de diciembre",
        ],
        "Contenido": [
            "Variables separables, estructura inicial y planteamiento del modelo",
            "Explicación del primer avance (máximo 10 minutos)",
            "Separables, lineales, factor integrante y exactas",
            "Explicación del segundo avance (máximo 10 minutos)",
            "Programa completo, no exactas, modelo y análisis numérico",
            "Sustentación completa (máximo 10 minutos)",
        ],
    })

    col_guia, col_autora = st.columns(2)
    with col_guia:
        _tarjeta(
            "Texto guía",
            "Dennis G. Zill, Ecuaciones diferenciales con aplicaciones de "
            "modelado.",
            "📚",
        )
    with col_autora:
        _tarjeta("Autora", "Vanessa Ruiz", "👩‍💻")
