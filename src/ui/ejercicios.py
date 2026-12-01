
import streamlit as st


def mostrar_ejercicio_opcion_multiple(
    clave,
    pregunta,
    opciones,
    respuesta_correcta,
    explicacion,
):
    """
    Muestra un ejercicio de opción múltiple y permite comprobar
    la respuesta seleccionada por el estudiante.

    Parámetros:
        clave: identificador único del ejercicio.
        pregunta: enunciado de la pregunta.
        opciones: lista de respuestas posibles.
        respuesta_correcta: respuesta que se considera correcta.
        explicacion: explicación del procedimiento o de la respuesta.
    """

    # Validar que existan opciones
    if not opciones:
        st.warning("Este ejercicio todavía no tiene opciones disponibles.")
        return

    # Validar que la respuesta correcta esté entre las opciones
    if respuesta_correcta not in opciones:
        st.error("Error en la configuración: la respuesta correcta no está en las opciones.")
        return

    # Mostrar pregunta y opciones
    # index=None: ninguna opción aparece marcada al inicio, para no
    # mostrar la respuesta correcta antes de que el estudiante elija.
    seleccion = st.radio(
        pregunta,
        opciones,
        index=None,
        key=f"{clave}_seleccion",
    )

    # Comprobar respuesta
    if st.button(
        "COMPROBAR RESPUESTA",
        key=f"{clave}_comprobar",
    ):
        if seleccion is None:
            st.warning("Primero selecciona una respuesta.")
        elif seleccion == respuesta_correcta:
            st.success("¡Correcto! Has seleccionado la respuesta adecuada.")
            st.info(f"Explicación: {explicacion}")
        else:
            st.error("Respuesta incorrecta. Intenta nuevamente.")
            st.info("Pista: revisa el procedimiento y analiza las opciones.")
