"""
Módulo de ayuda: qué hace cada módulo de VanessaEDO.

Todos los formatos de escritura listados aquí fueron comprobados
con el analizador (src/core/parser.py).
"""

import streamlit as st


MODULOS = [
    {
        "nombre": "Inicio",
        "que_hace": "Presenta el programa, sus herramientas y un primer "
                    "ejemplo de ecuación diferencial con su gráfica.",
        "contiene": "Descripción del proyecto, tarjetas de los módulos y el "
                    "ejemplo del crecimiento exponencial dy/dx = ky.",
    },
    {
        "nombre": "Introducción",
        "que_hace": "Explica qué es una ecuación diferencial y sus conceptos "
                    "básicos con ejemplos calculados por SymPy.",
        "contiene": "Definición, variables, orden, ejemplo ilustrado dy/dx = 2x "
                    "con familia de soluciones, tabla y gráfica, solución "
                    "general y particular, verificación, aplicaciones y métodos.",
    },
    {
        "nombre": "1. Ecuaciones de variables separables",
        "que_hace": "Resuelve ecuaciones de la forma dy/dx = f(x)·g(y) "
                    "separando las variables e integrando.",
        "contiene": "Explicación, aplicaciones reales, ejemplo resuelto, "
                    "formulario, práctica, pizarra, tipos de ecuaciones "
                    "separables, procedimiento explicado y gráficas con su "
                    "interpretación.",
    },
    {
        "nombre": "2. Ecuaciones lineales de primer orden",
        "que_hace": "Lleva la ecuación a la forma y' + P(x)y = Q(x), "
                    "identifica P y Q y la resuelve.",
        "contiene": "Explicación, aplicaciones, ejemplo, formulario, práctica, "
                    "pizarra con ejemplos, procedimiento con SymPy, tabla y "
                    "gráfica.",
    },
    {
        "nombre": "3. Factor integrante",
        "que_hace": "Calcula μ(x) = e^(∫P(x)dx), multiplica la ecuación y "
                    "obtiene la solución.",
        "contiene": "Deducción de la fórmula, ejemplo, pizarra, gráfica de "
                    "la solución y del factor integrante.",
    },
    {
        "nombre": "4. Ecuaciones exactas",
        "que_hace": "Comprueba M_y = N_x y construye la función potencial "
                    "F(x,y) = C.",
        "contiene": "Ejemplo en siete pasos, curvas de nivel, pizarra, "
                    "procedimiento, tabla y gráfica.",
    },
    {
        "nombre": "5. Ecuaciones no exactas",
        "que_hace": "Detecta que M_y ≠ N_x y busca un factor integrante "
                    "sencillo.",
        "contiene": "Comparación de derivadas parciales, cocientes de "
                    "μ(x) y μ(y), pizarra y verificación final.",
    },
    {
        "nombre": "6. Factor integrante en ecuaciones no exactas",
        "que_hace": "Calcula μ(x) o μ(y), verifica que la nueva ecuación sea "
                    "exacta y la resuelve.",
        "contiene": "Dos ejemplos resueltos (μ(x) y μ(y)), análisis de ambos "
                    "criterios para la ecuación ingresada y gráfica.",
    },
    {
        "nombre": "Modelo Lotka-Volterra",
        "que_hace": "Simula la interacción entre presas y depredadores con "
                    "Runge-Kutta de cuarto orden.",
        "contiene": "A. Qué es · B. Formulación, equilibrios y ejemplos · "
                    "C. Pizarra del modelo (ecuaciones con desarrollo paso a "
                    "paso) y parámetros · D. Resultados con una explicación "
                    "calculada debajo de cada gráfica · E. Tabla descargable · "
                    "F. Análisis y comparación de escenarios.",
    },
    {
        "nombre": "Módulo SymPy",
        "que_hace": "Explica el cálculo simbólico y resuelve expresiones "
                    "paso a paso, nombrando la regla aplicada (potencia, "
                    "producto, cadena, partes, sustitución...).",
        "contiene": "Qué es, para qué sirve, cómo funciona, operaciones, "
                    "formulario de funciones, ejemplos resueltos, calculadora "
                    "simbólica con ejemplos y resultados paso a paso.",
    },
    {
        "nombre": "Módulo NumPy",
        "que_hace": "Explica cómo NumPy convierte las soluciones en tablas, "
                    "gráficas y simulaciones.",
        "contiene": "Qué es, para qué sirve, cómo funciona, arreglos, "
                    "operaciones, funciones, evaluación numérica, tablas, "
                    "gráficas, aplicaciones en EDO y calculadora numérica "
                    "(funciones, estadística, vectores y matrices).",
    },
    {
        "nombre": "Ecuación desde imagen (OCR)",
        "que_hace": "Lee una ecuación desde una fotografía con Tesseract OCR, "
                    "indica a qué método corresponde y la abre en ese módulo.",
        "contiene": "Carga de imagen, imagen procesada, texto reconocido, "
                    "corrección, clasificación y botón para abrir el método.",
    },
    {
        "nombre": "Ayuda, Manual de usuario y Acerca del proyecto",
        "que_hace": "Documentación del programa.",
        "contiene": "Descripción de los módulos, instrucciones de uso paso a "
                    "paso y datos del proyecto.",
    },
]


def render_ayuda():
    st.title("Ayuda")

    st.write(
        "Aquí se explica qué hace cada módulo de VanessaEDO, cómo escribir "
        "las ecuaciones y cómo resolver los errores más frecuentes. Para "
        "instrucciones paso a paso, consulta el **Manual de usuario**."
    )

    st.header("Módulos del programa")

    for modulo in MODULOS:
        with st.expander(modulo["nombre"]):
            st.markdown(f"**¿Qué hace?** {modulo['que_hace']}")
            st.markdown(f"**¿Qué contiene?** {modulo['contiene']}")

    st.header("Estructura de cada método")
    st.table({
        "Sección": [
            "¿Qué es?",
            "¿Cómo funciona?",
            "¿Para qué sirve en la vida real?",
            "Ejemplo resuelto paso a paso",
            "Formulario matemático",
            "Práctica con retroalimentación",
            "Pizarra matemática",
            "Resultados",
        ],
        "Contenido": [
            "Explicación del método.",
            "Condiciones, procedimiento y ecuaciones donde aplica o no.",
            "Aplicaciones reales con su ecuación.",
            "Ejemplo calculado por el programa, con tabla y gráfica.",
            "Cada fórmula con sus símbolos, cuándo y cómo usarla.",
            "Preguntas de opción múltiple con explicación.",
            "Campo para escribir o pegar tu propia ecuación.",
            "Procedimiento, verificación, tabla y gráfica de tu ecuación.",
        ],
    })

    st.header("Cómo escribir expresiones")
    st.table({
        "Matemática": [
            "2x", "x²", "√x", "eˣ", "e^(2x)", "ln x", "sen x",
            "x·y", "π", "|x|",
        ],
        "Puedes escribir": [
            "2x  o  2*x",
            "x^2  o  x**2  o  x²",
            "sqrt(x)  o  √x",
            "exp(x)  o  e^x",
            "exp(2*x)  o  e^(2x)",
            "ln(x)  o  log(x)",
            "sin(x)  o  sen(x)",
            "x*y  o  x·y",
            "pi  o  π",
            "abs(x)",
        ],
    })
    st.info(
        "El programa entiende la multiplicación implícita (2xy = 2·x·y), la "
        "coma decimal (3,5), π, |x| y letras sueltas como constantes (k, a, "
        "b, m...). Las variables son x e y; e es el número de Euler. Debajo de "
        "la vista previa, cada pizarra indica con ✅ o ❌ si la ecuación "
        "corresponde o no a ese método y, si no, qué módulo usar."
    )

    st.header("Formato de la ecuación según el módulo")
    st.table({
        "Módulo": [
            "Variables separables",
            "Lineales y factor integrante",
            "Exactas, no exactas y factor integrante para no exactas",
            "Laboratorio SymPy",
            "Evaluador NumPy",
        ],
        "Formato": [
            "dy/dx = x*y   ·   y' = x/y   ·   x dx + y dy = 0",
            "y' + 2*y = x   ·   dy/dx + x*y = x^2",
            "(2*x+y)dx + (x+2*y)dy = 0   (dx y dy en cualquier orden)",
            "Solo el lado derecho f(x,y) de y' = f(x,y)",
            "Una función de x, por ejemplo 2*exp(3*x)",
        ],
    })

    st.header("Errores frecuentes y cómo resolverlos")
    st.table({
        "Mensaje o situación": [
            "«símbolos no permitidos: xy»",
            "«no es de variables separables»",
            "«La ecuación debe contener los diferenciales dx y dy»",
            "«Para este módulo utiliza la forma M dx + N dy = 0»",
            "La ecuación no es exacta",
            "No se encontró un factor integrante μ(x) ni μ(y)",
            "«No fue posible despejar la derivada»",
            "El punto inicial está fuera del dominio",
            "La gráfica no aparece",
        ],
        "Solución": [
            "Escribe x*y con signo de multiplicación.",
            "La derivada no se puede factorizar como f(x)·g(y); prueba con "
            "el módulo de ecuaciones lineales.",
            "Incluye dx y dy, por ejemplo (2*x+y)dx + (x+2*y)dy = 0.",
            "Pasa todos los términos al lado izquierdo para que quede = 0.",
            "Usa el módulo «Ecuaciones no exactas» y luego el de factor "
            "integrante.",
            "Los cocientes dependen de x e y a la vez; la ecuación necesita "
            "otro método.",
            "Revisa que la ecuación sea de primer orden y contenga y' o dy/dx.",
            "Elige otro x₀: en ese punto la ecuación o la solución no están "
            "definidas (por ejemplo x₀ = 0 en y' + y/x = 1).",
            "La solución puede tener singularidades o valores complejos en el "
            "intervalo; cambia x₀ o el intervalo.",
        ],
    })

    st.header("Herramientas utilizadas")
    st.markdown(
        "- **Python:** lenguaje de todo el programa.\n"
        "- **SymPy** (obligatoria): cálculo simbólico, resolución y "
        "verificación.\n"
        "- **NumPy** (obligatoria): evaluación numérica, tablas y simulación.\n"
        "- **Streamlit:** interfaz web.\n"
        "- **Matplotlib y Plotly:** gráficas.\n"
        "- **Pandas:** tablas y descarga en CSV."
    )
