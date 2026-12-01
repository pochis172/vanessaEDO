"""
Componentes visuales comunes a los seis métodos de resolución.

Orden de cada página:

    ¿Qué es?
    ¿Cómo funciona?
    ¿Para qué sirve en la vida real?
    Formulario matemático
    Ejemplo resuelto paso a paso
    Práctica con retroalimentación
    Pizarra matemática
    Resultados

El contenido de las secciones de texto vive en
src/ui/contenido_metodos.py; este módulo solo se encarga de mostrarlo.
"""

import streamlit as st


SECCIONES = {
    "A": "¿Qué es?",
    "B": "¿Cómo funciona?",
    "V": "¿Para qué sirve en la vida real?",
    "C": "Formulario matemático",
    "D": "Ejemplo resuelto paso a paso",
    "E": "Práctica con retroalimentación",
    "F": "Pizarra matemática",
    "G": "Resultados",
}


def titulo_seccion(clave, complemento=None):
    """Encabezado uniforme de una sección (sin letras ni numeración)."""
    texto = SECCIONES[clave]

    if complemento:
        texto = f"{texto}: {complemento}"

    st.header(texto)


def _mostrar_formula(formula):
    with st.container(border=True):
        st.markdown(f"**{formula['nombre']}**")
        st.latex(formula["latex"])

        if formula.get("explicacion"):
            st.write(formula["explicacion"])

        simbolos = formula.get("simbolos")

        if simbolos:
            st.table({
                "Símbolo": list(simbolos.keys()),
                "Significado": list(simbolos.values()),
            })

        if formula.get("cuando"):
            st.markdown(f"**Cuándo se utiliza:** {formula['cuando']}")

        if formula.get("como"):
            st.markdown(f"**Cómo se aplica:** {formula['como']}")


def mostrar_guia_metodo(contenido):
    """
    Muestra «¿Qué es?», «¿Cómo funciona?» y «¿Para qué sirve en la
    vida real?» a partir del diccionario de contenido del método.
    """

    # ¿QUÉ ES?
    titulo_seccion("A")

    for parrafo in _como_lista(contenido["que_es"]):
        st.write(parrafo)

    # ¿CÓMO FUNCIONA?
    titulo_seccion("B")

    for parrafo in _como_lista(contenido.get("explicacion")):
        st.write(parrafo)

    if contenido.get("condiciones"):
        st.markdown("**Condiciones para aplicar el método:**")
        st.markdown(
            "\n".join(f"- {item}" for item in contenido["condiciones"])
        )

    st.markdown("**Procedimiento:**")
    st.markdown(
        "\n".join(
            f"{numero}. {paso}"
            for numero, paso in enumerate(contenido["pasos"], start=1)
        )
    )

    deduccion = contenido.get("deduccion")

    if deduccion:
        with st.expander(deduccion["titulo"]):
            for explicacion, formula in deduccion["pasos"]:
                if explicacion:
                    st.write(explicacion)
                st.latex(formula)

    si_aplica = contenido.get("ejemplos_si")
    no_aplica = contenido.get("ejemplos_no")

    if si_aplica or no_aplica:
        col_si, col_no = st.columns(2)

        with col_si:
            st.markdown("**Ecuaciones donde sí se aplica**")
            for ejemplo in si_aplica or []:
                st.latex(ejemplo)

        with col_no:
            st.markdown("**Ecuaciones donde no se aplica**")
            for ejemplo, motivo in no_aplica or []:
                st.latex(ejemplo)
                st.caption(motivo)

    # ¿PARA QUÉ SIRVE EN LA VIDA REAL?
    aplicaciones = contenido.get("aplicaciones")

    if aplicaciones:
        titulo_seccion("V")

        for aplicacion in aplicaciones:
            if isinstance(aplicacion, dict):
                with st.container(border=True):
                    st.markdown(f"**{aplicacion['titulo']}**")
                    if aplicacion.get("latex"):
                        st.latex(aplicacion["latex"])
                    st.write(aplicacion["texto"])
            else:
                st.markdown(f"- {aplicacion}")

    # FORMULARIO MATEMÁTICO (después de las aplicaciones)
    mostrar_formulario(contenido)


def mostrar_formulario(contenido):
    """Muestra el formulario matemático del método."""
    titulo_seccion("C")

    if contenido.get("formulario_intro"):
        st.write(contenido["formulario_intro"])

    for formula in contenido["formulas"]:
        _mostrar_formula(formula)


def explicar_pizarra(formato, ejemplo):
    """Texto común que explica qué puede hacer la persona en la pizarra."""
    st.markdown(
        "En esta pizarra puedes **resolver tu propia ecuación**:\n\n"
        "1. **Escribe** la ecuación en el campo de texto o **pégala** desde "
        "el navegador o un documento con **Ctrl + V**.\n"
        "2. Si lo prefieres, **elige un ejemplo** en la lista que está debajo "
        "del campo; se cargará en el campo y podrás modificarlo.\n"
        "3. Usa el **teclado matemático** para insertar símbolos.\n"
        "4. Revisa la **vista previa** para comprobar que la ecuación se "
        "interpretó bien.\n"
        "5. Si quieres una solución particular, activa la **condición inicial**.\n"
        "6. Pulsa el botón para **resolver**: el programa mostrará cada paso, "
        "la verificación, la tabla y la gráfica."
    )
    st.caption(f"Formato: {formato}   ·   Ejemplo: {ejemplo}")


def _como_lista(valor):
    if not valor:
        return []
    if isinstance(valor, str):
        return [valor]
    return list(valor)
