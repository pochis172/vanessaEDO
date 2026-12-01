"""
Ecuación desde imagen (OCR).

Lee una ecuación diferencial desde una fotografía con Tesseract OCR,
permite corregir el texto reconocido, indica a qué método corresponde
y la abre en la pizarra de ese módulo.  No resuelve la ecuación aquí:
cada método la resuelve con su propio motor.
"""

import hashlib

import sympy as sp
import streamlit as st

from src.core.parser import clasificar_ecuacion, normalizar_texto
from src.core.verificacion import verificar_para_modulo


# módulo → (clave de página, clave del campo de su pizarra, nombre)
DESTINOS = {
    "separables": ("Ecuaciones de variables separables", "ecuacion_separable",
                   "1. Variables separables"),
    "lineales": ("Ecuaciones lineales de primer orden", "ecuacion_lineal_manual",
                 "2. Ecuaciones lineales"),
    "factor": ("Factor integrante", "factor_integrante_ecuacion",
               "3. Factor integrante"),
    "exactas": ("Ecuaciones exactas", "ecuaciones_exactas_ecuacion",
                "4. Ecuaciones exactas"),
    "no_exactas": ("Ecuaciones no exactas", "ecuaciones_no_exactas_ecuacion",
                   "5. Ecuaciones no exactas"),
    "factor_no_exactas": ("Factor integrante en ecuaciones no exactas",
                          "factor_integrante_no_exactas_ecuacion",
                          "6. Factor integrante (no exactas)"),
}


def modulos_compatibles(texto):
    """Lista de módulos (clave, mensaje) cuya verificación responde «sí»."""
    compatibles = []
    for modulo in DESTINOS:
        corresponde, mensaje = verificar_para_modulo(texto, modulo)
        if corresponde:
            compatibles.append((modulo, mensaje))
    return compatibles


def _abrir_en_modulo(modulo, texto):
    pagina, clave, _ = DESTINOS[modulo]
    st.session_state[clave] = texto
    st.session_state["pagina"] = pagina


def render_ocr():
    st.title("Ecuación desde imagen (OCR)")
    st.markdown(
        "Carga una fotografía o captura que contenga una ecuación diferencial. "
        "VanessaEDO reconoce sus caracteres con **Tesseract OCR**, te deja "
        "corregir el texto, te dice a qué método corresponde y la abre en la "
        "pizarra de ese módulo para resolverla paso a paso."
    )
    st.info(
        "El OCR puede confundir exponentes, signos y símbolos. Revisa siempre "
        "la transcripción antes de usarla."
    )

    from src.ocr.lector_imagen import configurar_tesseract, leer_ecuacion

    if configurar_tesseract() is None:
        st.error(
            "Tesseract OCR no está instalado en este computador. Instálalo con "
            "el archivo tesseract-ocr-w64-setup incluido en el instalador de "
            "VanessaEDO (o desde github.com/UB-Mannheim/tesseract) y vuelve a "
            "abrir el programa. Mientras tanto, puedes escribir la ecuación "
            "directamente en la pizarra de cada método."
        )
        return

    st.header("1. Cargar imagen")
    archivo = st.file_uploader(
        "Selecciona una imagen con una ecuación diferencial (PNG o JPG)",
        type=["png", "jpg", "jpeg"],
        key="ocr_archivo",
    )
    if archivo is None:
        st.caption("Selecciona una imagen para comenzar.")
        return

    identificador = hashlib.sha256(archivo.getvalue()).hexdigest()
    if st.session_state.get("ocr_archivo_id") != identificador:
        st.session_state["ocr_archivo_id"] = identificador
        st.session_state["ocr_texto_reconocido"] = ""
        st.session_state["ecuacion_ocr_manual"] = ""
        st.session_state["ocr_imagen_procesada"] = None
        st.session_state["ocr_error"] = None

    col_img, col_proc = st.columns(2, gap="large")
    col_img.image(archivo, caption="Imagen original", width="stretch")

    if st.button("RECONOCER ECUACIÓN", type="primary", width="stretch",
                 key="ocr_procesar"):
        try:
            with st.spinner("Procesando la imagen y reconociendo caracteres..."):
                _, procesada, texto = leer_ecuacion(archivo)
            st.session_state["ocr_imagen_procesada"] = procesada
            st.session_state["ocr_texto_reconocido"] = texto
            st.session_state["ecuacion_ocr_manual"] = texto
            st.session_state["ocr_error"] = None
        except Exception as error:
            st.session_state["ocr_error"] = str(error)

    if st.session_state.get("ocr_error"):
        st.error("No fue posible reconocer la imagen: "
                 + st.session_state["ocr_error"])
        return

    if st.session_state.get("ocr_imagen_procesada") is not None:
        col_proc.image(st.session_state["ocr_imagen_procesada"],
                       caption="Imagen procesada (escala de grises, contraste, "
                               "binarización Otsu)", width="stretch")

    if not st.session_state.get("ocr_texto_reconocido") and not st.session_state.get("ecuacion_ocr_manual"):
        return

    st.header("2. Texto reconocido")
    st.code(st.session_state.get("ocr_texto_reconocido") or "(sin texto)",
            language="text")

    st.header("3. Revisar y corregir")
    texto = st.text_input(
        "Corrige los caracteres mal reconocidos (puedes reescribir la ecuación):",
        key="ecuacion_ocr_manual",
    )
    if not texto.strip():
        return

    try:
        from src.core.parser import parsear_expresion  # noqa: F401
        st.markdown("**Ecuación interpretada**")
        st.code(normalizar_texto(texto), language="text")
    except Exception:
        pass

    st.header("4. ¿A qué método corresponde?")
    clasificacion = clasificar_ecuacion(texto)
    st.markdown(f"**Tipo identificado por SymPy:** {clasificacion['tipo']}")
    st.caption(clasificacion.get("explicacion", ""))
    if clasificacion.get("expresion") is not None:
        st.latex(sp.latex(clasificacion["expresion"]))

    compatibles = modulos_compatibles(texto)
    if not compatibles:
        st.error(
            "❌ La ecuación no corresponde a ninguno de los métodos de "
            "VanessaEDO. Revisa la transcripción: debe ser una ecuación de "
            "primer orden escrita con dy/dx, y' o con dx y dy."
        )
        return

    st.success(f"✅ La ecuación corresponde a {len(compatibles)} método(s):")
    for modulo, mensaje in compatibles:
        _, _, nombre = DESTINOS[modulo]
        col_m, col_b = st.columns([3, 1.3])
        col_m.markdown(f"**{nombre}** — {mensaje}")
        col_b.button(
            "Abrir en este módulo", key=f"ocr_abrir_{modulo}", width="stretch",
            on_click=_abrir_en_modulo, args=(modulo, texto),
        )
