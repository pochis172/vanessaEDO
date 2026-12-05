"""
Manual de usuario de VanessaEDO: instrucciones paso a paso.
"""

import streamlit as st


def render_manual_usuario():
    st.title("Manual de usuario")

    st.write(
        "Este manual explica, paso a paso, cómo instalar, abrir y usar "
        "VanessaEDO."
    )

    st.header("1. Instalación")
    st.markdown(
        "1. Instala **Python 3.14.5 (incluido en el instalador)** y "
        "agrégalo al PATH.\n"
        "2. Abre una terminal en la carpeta del proyecto.\n"
        "3. Crea el entorno virtual:"
    )
    st.code("python -m venv .venv", language="powershell")
    st.markdown("4. Actívalo (Windows PowerShell):")
    st.code(r".\.venv\Scripts\Activate.ps1", language="powershell")
    st.markdown("5. Instala las dependencias:")
    st.code("pip install -r requirements.txt", language="powershell")

    st.header("2. Abrir el programa")
    st.code("streamlit run app.py", language="powershell")
    st.markdown(
        "El programa se abre en el navegador en **http://localhost:8501**. "
        "Para cerrarlo, vuelve a la terminal y pulsa **Ctrl + C**."
    )

    st.header("3. Navegar por el programa")
    st.markdown(
        "- El **menú lateral** (a la izquierda) muestra todos los módulos a "
        "la vista, organizados en Menú principal, Métodos de resolución, "
        "Modelo matemático, Herramientas matemáticas, Documentación y "
        "Lectura de imágenes.\n"
        "- Basta **un clic** sobre un módulo para abrirlo.\n"
        "- El botón del módulo abierto aparece resaltado en morado.\n"
        "- Si el menú está oculto, ábrelo con la flecha **›** de la esquina "
        "superior izquierda."
    )

    st.header("4. Resolver una ecuación (cualquier método)")
    st.markdown(
        "1. Abre el método en el menú lateral.\n"
        "2. Baja hasta **Pizarra matemática**.\n"
        "3. **Escribe** la ecuación o **pégala** con **Ctrl + V**. En los "
        "métodos que lo tienen, también puedes elegir un ejemplo en la lista "
        "que está debajo del campo.\n"
        "4. Comprueba la **vista previa** y la **notificación** que aparece "
        "debajo: ✅ si la ecuación corresponde a ese método o ❌ si no "
        "(con el módulo que debes usar).\n"
        "5. (Opcional) Activa la **condición inicial** y escribe x₀ e y₀.\n"
        "6. Pulsa el botón **Resolver** (o **Analizar**).\n"
        "7. Lee el **procedimiento** paso a paso, la **verificación**, la "
        "**tabla** y la **gráfica** que aparecen debajo."
    )
    st.info(
        "Si cambias la ecuación o la condición inicial, vuelve a pulsar "
        "Resolver para actualizar los resultados."
    )

    st.header("5. Usar el teclado matemático")
    st.markdown(
        "1. Abre **Teclado matemático** debajo del campo de escritura.\n"
        "2. Elige una pestaña: Básico, Variables, Funciones, Constantes o "
        "la pestaña propia del método (por ejemplo dx y dy en exactas).\n"
        "3. Pulsa los botones: cada símbolo se agrega al final del campo.\n"
        "4. **Borrar** quita el último carácter; **Limpiar** vacía el campo."
    )

    st.header("6. Variables separables: tipos de ecuaciones")
    st.markdown(
        "Debajo de la pizarra de variables separables hay una lista "
        "desplegable con los **tipos de ecuaciones separables**. Al elegir un "
        "tipo verás su forma, cómo se separa y un ejemplo que puedes copiar y "
        "pegar en la pizarra."
    )

    st.header("7. Modelo Lotka-Volterra")
    st.markdown(
        "1. Abre **Lotka-Volterra** en el menú (grupo Modelo matemático).\n"
        "2. Lee las secciones **A** (qué es el modelo) y **B** (formulación, "
        "funcionamiento, equilibrios y ejemplos paso a paso).\n"
        "3. En **C. Pizarra del modelo y parámetros**, pestaña *Escribir las "
        "ecuaciones*, escribe dx/dt y dy/dt (por ejemplo 0.1*x - 0.02*x*y y "
        "0.01*x*y - 0.1*y) y pulsa **RESOLVER PASO A PASO Y SIMULAR**: verás "
        "la identificación de α, β, δ, γ, los equilibrios, la matriz "
        "jacobiana, la cantidad conservada y el primer paso de RK4. En la "
        "pestaña *Escribir los parámetros* puedes, en cambio, escribir α, β, δ, γ, "
        "las poblaciones iniciales y el tiempo. Todos deben ser positivos; "
        "con tiempo 200 se ven dos ciclos.\n"
        "4. Si usaste la pestaña de parámetros, pulsa **SIMULAR LOTKA-VOLTERRA**.\n"
        "5. En **D. Resultados** revisa las cuatro gráficas; debajo de cada "
        "una, el recuadro *¿Qué observamos en esta gráfica?* explica lo que "
        "muestra con los datos de tu simulación.\n"
        "6. **E. Tabla de resultados** muestra los datos y permite "
        "descargarlos en CSV; **F. Análisis de resultados** resume las "
        "conclusiones y permite comparar otro escenario."
    )

    st.header("8. Módulos SymPy y NumPy")
    st.markdown(
        "- **SymPy:** en la sección *7. Calculadora simbólica* escribe o pega "
        "una expresión (o elige un ejemplo de la lista), selecciona la "
        "operación —derivar, integrar, simplificar, expandir, factorizar, "
        "resolver, sustituir un valor o resolver una ecuación diferencial— y "
        "pulsa **Calcular con SymPy**. El desarrollo aparece en *8. "
        "Resultados paso a paso* e indica la regla aplicada (potencia, "
        "suma, producto, cadena, partes, sustitución...).\n"
        "- **NumPy:** en la sección *11. Calculadora numérica interactiva* "
        "elige el tipo de cálculo (evaluar una función, estadística de datos "
        "operaciones entre vectores u operaciones con matrices: suma, "
        "producto, transpuesta, determinante, inversa y sistemas A·x = b), "
        "escribe los datos o elige un ejemplo "
        "y pulsa el botón. En *10. Aplicaciones en ecuaciones diferenciales* "
        "puedes comparar Euler y RK4 con la solución exacta."
    )

    st.header("9. Ecuación desde imagen (OCR)")
    st.markdown(
        "1. Abre **Ecuación desde imagen** (último módulo del menú).\n"
        "2. Carga una foto o captura PNG/JPG con la ecuación y pulsa "
        "**RECONOCER ECUACIÓN**.\n"
        "3. Revisa el texto reconocido y corrígelo si hace falta.\n"
        "4. El programa indica a qué método corresponde; pulsa **Abrir en "
        "este módulo** y resuélvela allí paso a paso.\n\n"
        "Requiere Tesseract OCR instalado (se incluye en el instalador)."
    )

    st.header("10. Ejecutar las pruebas del programa")
    st.markdown("Con el entorno virtual activado:")
    st.code(
        "python -m pruebas.prueba_semana1\n"
        "python -m pruebas.prueba_semana8_11\n"
        "python -m pruebas.prueba_semana11_final\n"
        "python -m pruebas.prueba_modulos_finales\n"
        "python -m pruebas.prueba_app_streamlit",
        language="powershell",
    )
    st.caption("Cada batería termina con «OK» si todas las pruebas pasan.")

    st.header("11. Glosario")
    st.table({
        "Término": [
            "Ecuación diferencial",
            "Orden",
            "Solución general",
            "Condición inicial",
            "Solución particular",
            "Factor integrante",
            "Función potencial",
            "Equilibrio",
        ],
        "Significado": [
            "Ecuación que relaciona una función con sus derivadas.",
            "Orden de la derivada más alta (todos los métodos del programa "
            "son de primer orden).",
            "Familia de soluciones con una constante C.",
            "Valor conocido y(x₀) = y₀ que permite calcular C.",
            "La única solución de la familia que cumple la condición inicial.",
            "Función μ que, al multiplicar la ecuación, permite integrarla.",
            "Función F(x,y) cuyas derivadas parciales son M y N.",
            "Estado en el que las poblaciones dejan de cambiar.",
        ],
    })
