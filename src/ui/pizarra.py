import streamlit as st
import sympy as sp

from src.core.parser import (
    normalizar_texto,
    parsear_expresion,
)


# ============================================================
# BOTONES COMUNES DEL TECLADO MATEMÁTICO
# ============================================================

CATEGORIAS_COMUNES = {
    "BÁSICO": [
        ("0", "0"),
        ("1", "1"),
        ("2", "2"),
        ("3", "3"),
        ("4", "4"),
        ("5", "5"),
        ("6", "6"),
        ("7", "7"),
        ("8", "8"),
        ("9", "9"),
        (".", "."),
        ("+", "+"),
        ("−", "-"),
        ("×", "*"),
        ("÷", "/"),
        ("=", "="),
        ("(", "("),
        (")", ")"),
        ("^", "^"),
    ],

    "VARIABLES": [
        ("x", "x"),
        ("y", "y"),
        ("C", "C"),
        ("C₁", "C1"),
        ("C₂", "C2"),
    ],

    "FUNCIONES": [
        ("√(", "sqrt("),
        ("exp(", "exp("),
        ("ln(", "log("),
        ("sin(", "sin("),
        ("cos(", "cos("),
        ("tan(", "tan("),
    ],

    "CONSTANTES": [
        ("π", "pi"),
        ("e", "E"),
    ],
}


# ============================================================
# CATEGORÍAS SEGÚN EL MÓDULO
# ============================================================

def _categorias_para(prefijo):
    """
    Devuelve las categorías del teclado matemático
    según el módulo en el que se encuentre el usuario.

    Esto permite que la pizarra muestre únicamente
    botones útiles para el tipo de ecuación estudiada.
    """

    prefijo = (prefijo or "").lower()

    categorias = {
        nombre: list(botones)
        for nombre, botones in CATEGORIAS_COMUNES.items()
    }

    # ========================================================
    # ECUACIONES NO EXACTAS
    # ========================================================

    # Este caso debe comprobarse antes que "exacta",
    # porque la palabra "no_exacta" también contiene "exacta".

    if "no_exacta" in prefijo:
        categorias["ECUACIONES"] = [
            ("dx", "dx"),
            ("dy", "dy"),
            ("M", "M"),
            ("N", "N"),
        ]

    # ========================================================
    # ECUACIONES EXACTAS
    # ========================================================

    elif "exacta" in prefijo:
        categorias["ECUACIONES"] = [
            ("dx", "dx"),
            ("dy", "dy"),
            ("M", "M"),
            ("N", "N"),
        ]

    # ========================================================
    # ECUACIONES LINEALES
    # ========================================================

    elif (
        "lineal" in prefijo
        or "factor" in prefijo
        or "semana3" in prefijo
        or "semana4" in prefijo
    ):
        categorias["EDO LINEAL"] = [
            ("dy/dx", "dy/dx"),
            ("y'", "y'"),
            ("P(x)", "P(x)"),
            ("Q(x)", "Q(x)"),
        ]

    # ========================================================
    # VARIABLES SEPARABLES Y OTROS MÓDULOS
    # ========================================================

    else:
        categorias["EDO"] = [
            ("dy/dx", "dy/dx"),
            ("y'", "y'"),
        ]

    return categorias


# ============================================================
# AGREGAR SÍMBOLOS A LA PIZARRA
# ============================================================

def _agregar(clave_estado, valor):
    """
    Agrega el símbolo seleccionado al final
    del contenido actual de la pizarra.
    """

    st.session_state[clave_estado] = (
        st.session_state.get(clave_estado, "")
        + valor
    )


# ============================================================
# BORRAR ÚLTIMO CARÁCTER
# ============================================================

def _borrar_ultimo(clave_estado):
    """
    Elimina el último carácter escrito
    en la pizarra matemática.
    """

    texto = st.session_state.get(
        clave_estado,
        "",
    )

    if texto:
        st.session_state[clave_estado] = texto[:-1]


# ============================================================
# LIMPIAR PIZARRA
# ============================================================

def _limpiar(clave_estado):
    """
    Elimina completamente el contenido
    de la pizarra matemática.
    """

    st.session_state[clave_estado] = ""


# ============================================================
# TECLADO MATEMÁTICO INTERNO
# ============================================================

def _mostrar_teclado(clave_estado, prefijo):
    """
    Muestra un teclado matemático dinámico.

    Las categorías y botones cambian según
    el módulo seleccionado.
    """

    st.markdown("##### TECLADO MATEMÁTICO")

    st.caption(
        "El teclado cambia automáticamente según el módulo y muestra "
        "los símbolos compatibles con la ecuación que estás resolviendo."
    )

    categorias = _categorias_para(prefijo)

    tabs = st.tabs(
        list(categorias.keys())
    )

    for tab, (nombre, botones) in zip(
        tabs,
        categorias.items(),
    ):
        with tab:

            columnas = st.columns(6)

            for indice, (etiqueta, valor) in enumerate(botones):

                with columnas[indice % 6]:

                    st.button(
                        etiqueta,
                        key=f"{prefijo}_{nombre}_{indice}",
                        width="stretch",
                        on_click=_agregar,
                        args=(
                            clave_estado,
                            valor,
                        ),
                    )

    # ========================================================
    # BOTONES BORRAR Y LIMPIAR
    # ========================================================

    st.markdown("---")

    col1, col2, _ = st.columns(
        [1, 1, 4]
    )

    with col1:

        st.button(
            "⌫ Borrar",
            key=f"{prefijo}_borrar",
            width="stretch",
            on_click=_borrar_ultimo,
            args=(clave_estado,),
        )

    with col2:

        st.button(
            "🗑 Limpiar",
            key=f"{prefijo}_limpiar",
            width="stretch",
            on_click=_limpiar,
            args=(clave_estado,),
        )


# ============================================================
# MOSTRAR SOLAMENTE EL TECLADO
# ============================================================

def mostrar_teclado_matematico(
    clave_estado,
    prefijo,
):
    """
    Muestra únicamente el teclado matemático.

    Esta función es útil cuando app.py necesita mostrar
    primero la pizarra, después ejemplos y finalmente
    el teclado matemático.
    """

    _mostrar_teclado(
        clave_estado,
        prefijo,
    )


# ============================================================
# PIZARRA MATEMÁTICA
# ============================================================

def mostrar_pizarra_matematica(
    clave_estado,
    prefijo,
    incluir_teclado=True,
    ejemplos=None,
    instrucciones=None,
    incluir_vista_previa=True,
    contenido_bajo_campo=None,
    modulo=None,
):
    """
    Muestra la pizarra matemática.

    Permite:
    - escribir ecuaciones manualmente;
    - pegar ecuaciones desde el navegador;
    - utilizar el teclado matemático;
    - visualizar una representación matemática previa.

    El parámetro incluir_teclado permite decidir si
    el teclado aparece inmediatamente debajo de la
    pizarra o si app.py lo mostrará posteriormente.
    """

    st.markdown("#### PIZARRA MATEMÁTICA")

    st.caption(
        instrucciones
        or (
            "Puedes escribir la ecuación o copiarla desde el navegador "
            "y pegarla con Ctrl + V."
        )
    )

    # ========================================================
    # EJEMPLO SEGÚN EL MÓDULO
    # ========================================================

    if "no_exacta" in prefijo:

        ejemplo = "2*y dx+x dy=0"

    elif "exacta" in prefijo:

        ejemplo = "(2*x+y)dx+(x+2*y)dy=0"

    elif "lineal" in prefijo:

        ejemplo = "dy/dx+y=x"

    elif "separable" in prefijo:

        ejemplo = "dy/dx=x*y"

    else:

        ejemplo = "dy/dx=x+y"

    # ========================================================
    # CAMPO DE ENTRADA
    # ========================================================

    texto = st.text_input(
        "Escribe o pega tu ecuación diferencial:",
        key=clave_estado,
        placeholder=f"Ejemplo: {ejemplo}",
    )

    # Los ejemplos orientativos van debajo del campo de escritura.
    if ejemplos:
        clave_ejemplo = f"{prefijo}_ejemplo"
        st.selectbox(
            "Ejemplos orientativos (seleccionar carga la ecuación)",
            ["— Selecciona un ejemplo —", *ejemplos.keys()],
            key=clave_ejemplo,
            on_change=_cargar_ejemplo,
            args=(clave_ejemplo, clave_estado, ejemplos),
        )

    # ========================================================
    # MOSTRAR TECLADO SI CORRESPONDE
    # ========================================================

    # Contenido adicional justo debajo del campo (por ejemplo, la lista
    # de tipos de ecuaciones en variables separables).
    if contenido_bajo_campo is not None:
        contenido_bajo_campo()

    if incluir_teclado:

        _mostrar_teclado(
            clave_estado,
            prefijo,
        )

    if incluir_vista_previa:
        mostrar_vista_previa_matematica(texto, modulo)

    return texto


@st.cache_data(max_entries=512, show_spinner=False)
def _verificar_cache(texto, modulo):
    from src.core.verificacion import verificar_para_modulo
    return verificar_para_modulo(texto, modulo)


def mostrar_verificacion_modulo(texto, modulo):
    """Notificación: ¿la ecuación corresponde a este método?"""
    if not modulo or not str(texto or "").strip():
        return
    corresponde, mensaje = _verificar_cache(str(texto), modulo)
    if corresponde is True:
        st.success("✅ " + mensaje)
    elif corresponde is False:
        st.error("❌ " + mensaje)
    else:
        st.info(mensaje)


def mostrar_vista_previa_matematica(texto, modulo=None):
    try:
        _dibujar_vista_previa(texto)
    finally:
        mostrar_verificacion_modulo(texto, modulo)


def _dibujar_vista_previa(texto):
    st.markdown("##### Vista previa")
    texto_limpio = " ".join(str(texto).split())
    texto_normalizado = normalizar_texto(texto_limpio)

    if not texto_normalizado.strip():
        st.caption("Completa la ecuación para visualizarla.")
        return

    try:
        compacto = texto_normalizado.replace(" ", "")
        if compacto.startswith("dy/dx="):
            expresion = parsear_expresion(compacto.split("=", 1)[1])
            st.latex(r"\frac{dy}{dx}=" + sp.latex(expresion))
        elif compacto.startswith("y'="):
            expresion = parsear_expresion(compacto.split("=", 1)[1])
            st.latex(r"y'=" + sp.latex(expresion))
        elif "=" not in texto_normalizado and all(
            simbolo not in texto_normalizado for simbolo in ("dx", "dy", "dt")
        ):
            expresion = parsear_expresion(texto_normalizado)
            st.latex(sp.latex(expresion))
        else:
            vista = texto_normalizado.replace("**", "^").replace("*", r"\,")
            vista = vista.replace("dx", r"\,dx").replace("dy", r"\,dy")
            vista = vista.replace("^2", "^{2}").replace("^3", "^{3}")
            st.latex(vista)
    except Exception as error:
        st.warning(
            "La vista previa todavía no puede interpretar "
            "completamente la ecuación."
        )
        st.code(texto_normalizado, language="text")
        st.caption(f"Detalle técnico: {error}")


def mostrar_formula_ingresada(texto):
    st.markdown("##### Fórmula ingresada")
    if texto and texto.strip():
        st.code(texto, language="text")
    else:
        st.caption("Aún no se ha ingresado una ecuación.")


def _cargar_ejemplo(clave_ejemplo, clave_estado, ejemplos):
    seleccionado = st.session_state.get(clave_ejemplo)
    if seleccionado in ejemplos:
        st.session_state[clave_estado] = ejemplos[seleccionado]