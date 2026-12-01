def obtener_estilos():
    return """
    <style>
    .stApp {
        background: #FFFFFF;
        color: #111111;
        font-size: 19px;
    }

    html,
    body,
    [class*="css"] {
        font-family: "Segoe UI", sans-serif;
        font-size: 19px;
    }

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    .main .block-container,
    [data-testid="stAppViewContainer"] .main .block-container {
        border: 1px solid #111111;
        border-radius: 8px;
        box-sizing: border-box;
        margin: 14px auto;
        min-height: calc(100vh - 28px);
        padding-left: 3rem;
        padding-right: 3rem;
    }

    .example-panel {
        border: 1px solid #D7C3EA;
        border-radius: 14px;
        background: #FFFFFF;
        padding: 18px 22px;
        margin: 18px 0 26px 0;
        box-shadow: 0 5px 16px rgba(74, 44, 99, 0.06);
    }

    .example-panel-title {
        color: #65358C !important;
        font-size: 22px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    h1,
    h2,
    h3,
    p,
    span,
    label,
    li {
        color: #111111 !important;
    }

    h1 {
        font-size: 44px !important;
        font-weight: 800 !important;
        color: #3B1D5A !important;
    }

    h2 {
        font-size: 30px !important;
        font-weight: 700 !important;
        color: #4A2470 !important;
        margin-top: 1.2rem !important;
    }

    h3 {
        font-size: 24px !important;
        font-weight: 700 !important;
    }

    h4 {
        font-size: 20px !important;
        font-weight: 700 !important;
    }

    /* Streamlit envuelve el texto de los títulos en un <span>;
       sin esto heredaría el tamaño de párrafo (19 px). */
    h1 span,
    h2 span,
    h3 span,
    h4 span {
        font-size: inherit !important;
        color: inherit !important;
    }

    /* Texto de lectura: tamaño cómodo en todos los módulos. */
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] span {
        font-size: 20px !important;
        line-height: 1.6 !important;
    }

    /* Los títulos conservan su propio tamaño (la regla anterior
       también alcanza al <span> que Streamlit pone dentro de h1–h4). */
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h1 span,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h2 span,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h3 span,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h4 span {
        font-size: inherit !important;
        line-height: 1.25 !important;
    }

    [data-testid="stMain"] [data-testid="stCaptionContainer"],
    [data-testid="stMain"] [data-testid="stCaptionContainer"] p {
        font-size: 17px !important;
        line-height: 1.5 !important;
    }

    [data-testid="stMain"] [data-testid="stTable"] td,
    [data-testid="stMain"] [data-testid="stTable"] th {
        font-size: 18px !important;
    }

    [data-testid="stMain"] [data-testid="stWidgetLabel"] p {
        font-size: 18px !important;
        font-weight: 600 !important;
    }

    .ocr-transcripcion {
        padding: 22px 26px;
        margin: 12px 0 18px 0;
        border: 1px solid #E0D5EB;
        border-radius: 14px;
        background: #FAF7FD;
        color: #21112F;
        font-family: "Segoe UI", sans-serif;
        font-size: 24px;
        font-weight: 700;
        line-height: 1.4;
        text-align: center;
        overflow-wrap: anywhere;
    }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid #D8C8E8;
        background: #FFFFFF;
        color: #111111 !important;
        font-weight: 650;
        min-height: 44px;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        border-color: #7B4AA3;
        box-shadow: 0 4px 14px rgba(123, 74, 163, 0.12);
    }

    .stButton > button[kind="primary"] {
        background: #7B4AA3;
        border: 1px solid #65358C;
        color: #FFFFFF !important;
    }

    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] span {
        color: #FFFFFF !important;
    }

    .stTextInput input,
    .stNumberInput input,
    textarea {
        background: #FFFFFF !important;
        border: 1px solid #C9D0D8 !important;
        border-radius: 10px !important;
        color: #111111 !important;
        font-size: 18px !important;
    }

    .stTextInput input:focus,
    .stNumberInput input:focus,
    textarea:focus {
        border-color: #7B4AA3 !important;
        box-shadow: 0 0 0 2px rgba(123, 74, 163, 0.12) !important;
    }

    .tarjeta {
        background: #FFFFFF;
        border: 1px solid #E0D5EB;
        border-radius: 12px;
        padding: 22px;
        margin-bottom: 18px;
        box-shadow: 0 6px 22px rgba(17, 24, 39, 0.06);
    }

    .tarjeta-destacada {
        background: #FAF7FD;
        border: 1px solid #E0D5EB;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 18px;
    }

    .inicio-hero {
        display: grid;
        grid-template-columns: minmax(0, 1.2fr) minmax(330px, 0.8fr);
        gap: 28px;
        align-items: center;
        padding: 28px 10px 24px 10px;
        margin-bottom: 20px;
    }

    .inicio-kicker,
    .inicio-section-title,
    .inicio-graph-title {
        color: #7B4AA3;
        font-size: 15px;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    .inicio-brand {
        font-size: clamp(48px, 6vw, 76px);
        font-weight: 900;
        line-height: 0.98;
        letter-spacing: -0.04em;
        margin: 8px 0 12px 0;
    }

    .inicio-brand span {
        color: #111111 !important;
    }

    .inicio-brand strong {
        color: #8B5BC2 !important;
    }

    .inicio-hero-copy h2 {
        color: #21112F !important;
        font-size: 30px !important;
        line-height: 1.12;
        margin: 0 0 14px 0;
    }

    .inicio-welcome-line {
        color: #7B4AA3;
        font-size: 24px;
        font-weight: 800;
        margin: 0 0 12px 0;
    }

    .inicio-hero-copy p {
        max-width: 720px;
        font-size: 18px !important;
        line-height: 1.5 !important;
    }

    .inicio-badge {
        display: inline-block;
        margin-top: 12px;
        padding: 9px 16px;
        border-radius: 999px;
        background: #F0E6F8;
        color: #65358C;
        font-size: 15px;
        font-weight: 700;
    }

    .inicio-hero-visual {
        min-height: 260px;
        position: relative;
        overflow: hidden;
        border-radius: 28px;
        background: radial-gradient(circle at 50% 45%, #FFFFFF 0%, #F2E8FA 48%, #E5D5F1 100%);
        border: 1px solid #E0D5EB;
        box-shadow: 0 14px 30px rgba(74, 44, 99, 0.1);
        text-align: center;
    }

    .visual-equation {
        position: relative;
        z-index: 2;
        padding-top: 34px;
        color: #2D1640;
        font-size: 34px;
        font-weight: 800;
    }

    .visual-orbit {
        position: absolute;
        left: 18%;
        right: 18%;
        height: 76px;
        border: 2px solid rgba(123, 74, 163, 0.36);
        border-radius: 50%;
        transform: rotate(-16deg);
    }

    .orbit-one { top: 78px; }
    .orbit-two { top: 104px; transform: rotate(16deg); border-color: rgba(37, 99, 235, 0.24); }

    .visual-node {
        position: absolute;
        z-index: 2;
        padding: 10px 14px;
        border-radius: 16px;
        background: #FFFFFF;
        color: #321B46;
        box-shadow: 0 5px 15px rgba(50, 27, 70, 0.12);
        font-weight: 800;
    }

    .node-top { top: 82px; left: 10%; }
    .node-bottom { right: 10%; bottom: 60px; }

    .visual-arrow {
        position: absolute;
        top: 116px;
        right: 29%;
        color: #7B4AA3;
        font-size: 34px;
        font-weight: 900;
    }

    .inicio-hero-visual p {
        position: absolute;
        z-index: 2;
        bottom: 10px;
        width: 100%;
        color: #65358C !important;
        font-size: 15px !important;
        font-style: italic;
    }

    .inicio-section-title {
        margin: 10px 0 14px 2px;
        font-size: 18px;
    }

    .inicio-card {
        min-height: 126px;
        display: flex;
        align-items: center;
        gap: 13px;
        position: relative;
        padding: 18px;
        margin-bottom: 16px;
        background: #FFFFFF;
        border: 1px solid #E0D5EB;
        border-radius: 16px;
        box-shadow: 0 8px 20px rgba(74, 44, 99, 0.07);
    }

    .inicio-card-icon {
        flex: 0 0 54px;
        width: 54px;
        height: 54px;
        display: grid;
        place-items: center;
        border-radius: 13px;
        background: linear-gradient(145deg, #B18AE0, #7B4AA3);
        color: #FFFFFF;
        font-size: 25px;
        font-weight: 800;
    }

    .inicio-card-content {
        padding-right: 26px;
    }

    .inicio-card h3 {
        margin: 0 0 4px 0;
        color: #21112F !important;
        font-size: 19px !important;
    }

    .inicio-card p {
        margin: 0;
        color: #4B5563 !important;
        font-size: 15px !important;
        line-height: 1.28 !important;
    }

    .inicio-card-arrow {
        position: absolute;
        right: 16px;
        color: #7B4AA3;
        font-size: 28px;
        font-weight: 700;
    }

    .inicio-welcome {
        padding: 25px;
        border-radius: 18px;
        background: linear-gradient(135deg, #F0E6F8 0%, #FAF7FD 100%);
        border: 1px solid #E0D5EB;
    }

    .inicio-welcome-title {
        color: #21112F;
        font-size: 27px;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .inicio-welcome p,
    .inicio-welcome em {
        font-size: 17px !important;
        line-height: 1.45 !important;
    }

    .inicio-formula-label {
        margin-top: 18px;
        color: #7B4AA3;
        font-size: 15px;
        font-weight: 800;
    }

    .inicio-formula,
    .inicio-formula-result {
        margin-top: 10px;
        padding: 14px;
        border-radius: 12px;
        background: #FFFFFF;
        color: #21112F;
        font-size: 22px;
        text-align: center;
    }

    .inicio-formula-result {
        margin-left: auto;
        max-width: 250px;
        background: #EADAF5;
        color: #65358C;
        font-weight: 800;
    }

    @media (max-width: 900px) {
        .inicio-hero { grid-template-columns: 1fr; }
        .inicio-hero-visual { min-height: 220px; }
    }

    [data-testid="stExpander"] summary p,
    [data-testid="stTabs"] button {
        font-size: 17px !important;
        font-weight: 700 !important;
    }

    .stCaption,
    [data-testid="stCaptionContainer"] {
        font-size: 14px !important;
    }

    .etiqueta {
        display: inline-block;
        padding: 6px 12px;
        border-radius: 999px;
        background: #F0E6F8;
        color: #65358C !important;
        font-size: 0.83rem;
        font-weight: 700;
        margin-bottom: 8px;
    }

    .resultado-final {
        background: #FAF7FD;
        border-left: 5px solid #7B4AA3;
        border-radius: 10px;
        padding: 20px;
        margin-top: 15px;
    }

    .caja-explicacion {
        background: #FAF7FD;
        border-left: 4px solid #9366B8;
        border-radius: 10px;
        padding: 15px 18px;
        margin: 10px 0 18px 0;
    }

    .footer {
        text-align: center;
        color: #4B5563 !important;
        font-size: 0.85rem;
        padding: 30px 0 10px 0;
    }

    .notranslate {
        translate: no !important;
    }
    </style>
    """
