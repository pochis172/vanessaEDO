"""Componentes de interfaz compartidos por varias páginas."""

import html

import streamlit as st


CONFIG_GRAFICA = {
    "displaylogo": False,
    "responsive": True,
    "scrollZoom": True,
    "displayModeBar": True,
}


def mostrar_grafica(
    figura,
    explicacion,
    key=None,
):
    if figura is None:
        st.info(
            "No fue posible generar una representación gráfica "
            "válida para esta solución."
        )
        return

    st.plotly_chart(
        figura,
        width="stretch",
        config=CONFIG_GRAFICA,
        key=key,
    )

    mostrar_caja_interpretacion(explicacion)


def mostrar_caja_interpretacion(explicacion):
    """
    Cuadro «¿Cómo interpretar esta gráfica?». Acepta un texto o una
    lista de textos (que se muestran como viñetas).
    """
    if isinstance(explicacion, (list, tuple)):
        elementos = "".join(
            f"<li>{html.escape(str(linea))}</li>" for linea in explicacion
        )
        cuerpo = f"<ul>{elementos}</ul>"
    else:
        cuerpo = f"<p>{html.escape(str(explicacion))}</p>"

    st.markdown(
        f"""
        <div class="caja-explicacion">
            <h3>¿CÓMO INTERPRETAR ESTA GRÁFICA?</h3>
            {cuerpo}
        </div>
        """,
        unsafe_allow_html=True,
    )
