"""
Menú lateral de VanessaEDO.

Estructura (todo visible, sin grupos desplegables):

    Identidad del proyecto
    MENÚ PRINCIPAL · MÉTODOS DE RESOLUCIÓN · MODELO MATEMÁTICO
    HERRAMIENTAS MATEMÁTICAS · DOCUMENTACIÓN · LECTURA DE IMÁGENES
    Autoría

Cada opción es un botón: un solo clic abre el módulo y lo deja resaltado.
"""

import streamlit as st


# (clave de página, clave del botón, etiqueta, icono, nombre completo)
GRUPOS_MENU = [
    {
        "titulo": "MENÚ PRINCIPAL",
        "opciones": [
            ("INICIO", "menu_inicio", "Inicio", ":material/home:",
             "Página de inicio de VanessaEDO"),
            ("INTRODUCCION", "menu_introduccion", "Introducción",
             ":material/auto_stories:",
             "Introducción a las ecuaciones diferenciales"),
        ],
    },
    {
        "titulo": "MÉTODOS DE RESOLUCIÓN",
        "opciones": [
            ("Ecuaciones de variables separables", "menu_separables",
             "1. Variables separables", ":material/call_split:",
             "Ecuaciones de variables separables"),
            ("Ecuaciones lineales de primer orden", "menu_lineales_primer_orden",
             "2. Ecuaciones lineales", ":material/show_chart:",
             "Ecuaciones lineales de primer orden"),
            ("Factor integrante", "menu_factor_integrante",
             "3. Factor integrante", ":material/functions:",
             "Factor integrante"),
            ("Ecuaciones exactas", "menu_exactas",
             "4. Ecuaciones exactas", ":material/task_alt:",
             "Ecuaciones exactas"),
            ("Ecuaciones no exactas", "menu_no_exactas",
             "5. Ecuaciones no exactas", ":material/rule:",
             "Ecuaciones no exactas"),
            ("Factor integrante en ecuaciones no exactas",
             "menu_factor_integrante_no_exactas",
             "6. Factor integrante (no exactas)", ":material/build:",
             "Factor integrante para ecuaciones no exactas"),
        ],
    },
    {
        "titulo": "MODELO MATEMÁTICO",
        "opciones": [
            ("MODELO LOTKA–VOLTERRA", "menu_lotka", "Modelo Lotka-Volterra",
             ":material/pets:", "Modelo depredador-presa de Lotka-Volterra"),
        ],
    },
    {
        "titulo": "HERRAMIENTAS MATEMÁTICAS",
        "opciones": [
            ("Variables con SymPy", "menu_sympy", "Módulo SymPy",
             ":material/calculate:", "Cálculo simbólico con SymPy"),
            ("Pruebas numéricas con NumPy", "menu_numpy", "Módulo NumPy",
             ":material/grid_on:", "Cálculo numérico con NumPy"),
        ],
    },
    {
        "titulo": "DOCUMENTACIÓN",
        "opciones": [
            ("AYUDA", "menu_ayuda", "Ayuda", ":material/help:", "Ayuda"),
            ("MANUAL", "menu_manual", "Manual de usuario",
             ":material/menu_book:", "Manual de usuario"),
            ("ACERCA", "menu_acerca", "Acerca del proyecto",
             ":material/info:", "Acerca del proyecto"),
        ],
    },
    {
        "titulo": "LECTURA DE IMÁGENES",
        "opciones": [
            ("IMAGEN", "menu_imagen", "Ecuación desde imagen",
             ":material/photo_camera:",
             "Reconocer una ecuación desde una imagen (OCR)"),
        ],
    },
]


ESTILOS_MENU = """
<style>
/* ---------- Panel lateral ---------- */
section[data-testid="stSidebar"] {
    width: 420px !important;
    min-width: 420px !important;
    background: linear-gradient(180deg, #FBF8FE 0%, #F3EAFA 100%);
    border-right: 1px solid #E3D6F0;
}

/* Menos espacio vacío sobre la identidad */
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
    height: 2.4rem !important;
    min-height: 2.4rem !important;
    padding-top: 0.4rem !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding: 0 1rem 1.5rem 1rem;
}

section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding-top: 0 !important;
}

section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.15rem;
}

/* ---------- Identidad (arriba) ---------- */
.identidad-vanessaedo {
    padding: 1.1rem 1rem 1.15rem 1rem;
    border-radius: 16px;
    background: linear-gradient(135deg, #F1E6FB 0%, #E2CFF5 100%);
    border: 1px solid #D4BDEA;
    text-align: center;
    box-shadow: 0 4px 14px rgba(74, 36, 112, 0.12);
}

.identidad-vanessaedo .identidad-marca {
    font-size: 30px;
    font-weight: 900;
    letter-spacing: 1.5px;
    color: #3B1D5A;
    line-height: 1.1;
}

.identidad-vanessaedo .identidad-marca strong {
    color: #7B4AA3;
}

.identidad-vanessaedo .identidad-texto {
    margin-top: 0.55rem;
    font-size: 16.5px;
    line-height: 1.45;
    color: #3B1D5A;
}


/* ---------- Títulos de grupo ---------- */
.menu-grupo {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    margin: 1.05rem 0 0 0.1rem;
    padding-bottom: 0.6rem;
    font-size: 16.5px;
    font-weight: 800;
    letter-spacing: 1.3px;
    color: #6A3B92;
}

/* Streamlit pone margin-bottom: -19px al contenedor de cada markdown;
   con eso el botón resaltado (y su sombra) subía y tapaba el título del
   grupo. Se anula solo en los títulos del menú. */
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(.menu-grupo) {
    margin-bottom: 0 !important;
}

.menu-grupo::after {
    content: "";
    flex: 1;
    height: 1px;
    background: #DCCAEC;
}

/* ---------- Botones de navegación ---------- */
section[data-testid="stSidebar"] .stButton button {
    width: 100%;
    min-height: 50px;
    justify-content: flex-start;
    padding: 0.4rem 0.95rem;
    border-radius: 12px;
    border: 1px solid transparent;
    background: transparent;
    color: #2A1640 !important;
    font-weight: 600;
    transition: background 0.15s ease, border-color 0.15s ease;
}

/* El texto de ayuda (tooltip) envuelve el botón: debe ocupar todo el ancho */
section[data-testid="stSidebar"] .stButton [data-testid="stTooltipIcon"],
section[data-testid="stSidebar"] .stButton [data-testid="stTooltipHoverTarget"] {
    width: 100% !important;
}

/* Icono + texto alineados a la izquierda */
section[data-testid="stSidebar"] .stButton button > div,
section[data-testid="stSidebar"] .stButton button > div > span {
    width: 100%;
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center;
    gap: 0.75rem;
}

section[data-testid="stSidebar"] .stButton button [data-testid="stMarkdownContainer"] {
    min-width: 0;
    flex: 1 1 auto;
    text-align: left;
}

section[data-testid="stSidebar"] .stButton button p {
    font-size: 20px !important;
    font-weight: 600 !important;
    line-height: 1.3 !important;
    text-align: left;
    white-space: normal;
    color: inherit !important;
}

/* Iconos más visibles */
section[data-testid="stSidebar"] .stButton button [data-testid="stIconMaterial"] {
    font-size: 26px !important;
    color: #7B4AA3;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background: #EBDDF8;
    border-color: #D4BDEA;
}

/* Módulo seleccionado */
section[data-testid="stSidebar"] .stButton button[kind="primary"],
section[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
    background: #7B4AA3 !important;
    border-color: #65358C !important;
    color: #FFFFFF !important;
    box-shadow: 0 4px 12px rgba(123, 74, 163, 0.3);
}

section[data-testid="stSidebar"] .stButton button[kind="primary"] p,
section[data-testid="stSidebar"] .stButton button[kind="primary"] span,
section[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] p,
section[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] span,
section[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] [data-testid="stIconMaterial"] {
    color: #FFFFFF !important;
}

/* ---------- Autoría (al final) ---------- */
.menu-autoria {
    margin-top: 1.4rem;
    padding: 0.9rem 0.8rem;
    border-top: 2px solid #DCCAEC;
    text-align: center;
    font-size: 15px;
    color: #4A2470;
}

.menu-autoria strong {
    color: #7B4AA3;
}

/* ---------- Pantallas pequeñas ---------- */
@media (max-width: 768px) {
    section[data-testid="stSidebar"] {
        width: 88vw !important;
        min-width: 88vw !important;
    }
}
</style>
"""


IDENTIDAD_HTML = """
<div class="identidad-vanessaedo">
    <div class="identidad-marca">VANESSA<strong>EDO</strong></div>
    <div class="identidad-texto">
        Herramienta educativa para el estudio de las ecuaciones diferenciales.
    </div>
</div>
"""

AUTORIA_HTML = """
<div class="menu-autoria">Desarrollado por <strong>Vanessa Ruiz</strong></div>
"""


def _cambiar_pagina(pagina):
    st.session_state["pagina"] = pagina


def _boton(pagina, clave, etiqueta, icono, nombre_completo):
    st.button(
        etiqueta,
        key=clave,
        icon=icono,
        help=nombre_completo,
        width="stretch",
        type="primary" if st.session_state["pagina"] == pagina else "secondary",
        on_click=_cambiar_pagina,
        args=(pagina,),
    )


def render_menu():
    """Dibuja el menú lateral: identidad, módulos y autoría."""
    with st.sidebar:
        st.markdown(ESTILOS_MENU, unsafe_allow_html=True)
        st.html(IDENTIDAD_HTML)

        for grupo in GRUPOS_MENU:
            st.markdown(
                f'<div class="menu-grupo">{grupo["titulo"]}</div>',
                unsafe_allow_html=True,
            )
            for opcion in grupo["opciones"]:
                _boton(*opcion)

        st.html(AUTORIA_HTML)
