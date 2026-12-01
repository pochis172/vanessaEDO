import numpy as np
import sympy as sp
import plotly.graph_objects as go
import matplotlib.pyplot as plt

from src.core.parser import x, y


# ============================================================
# ESTILO GENERAL
# ============================================================


def aplicar_estilo_profesional(
    figura,
    titulo,
    titulo_x,
    titulo_y,
    altura=550,
):
    """Aplica un estilo visual común sin mezclar el significado de cada módulo."""

    figura.update_layout(
        title=dict(
            text=titulo,
            font=dict(size=24),
            x=0.01,
            xanchor="left",
        ),
        xaxis_title=titulo_x,
        yaxis_title=titulo_y,
        template="plotly_white",
        height=altura,
        margin=dict(l=60, r=40, t=90, b=60),
        font=dict(size=15),
        hovermode="closest",
        legend=dict(
            orientation="h",
            y=1.10,
            x=0,
        ),
    )

    figura.update_xaxes(
        showgrid=True,
        gridcolor="#E5E7EB",
        zeroline=True,
        zerolinecolor="#9CA3AF",
    )

    figura.update_yaxes(
        showgrid=True,
        gridcolor="#E5E7EB",
        zeroline=True,
        zerolinecolor="#9CA3AF",
    )

    return figura


# ============================================================
# UTILIDADES INTERNAS
# ============================================================


def _extraer_rhs(solucion):
    """Obtiene la expresión y(x) de una igualdad o devuelve la expresión recibida."""

    if isinstance(solucion, sp.Equality):
        return solucion.rhs

    return solucion



def _agregar_punto_inicial(figura, punto_inicial):
    """Agrega la condición inicial usando valores numéricos serializables por Plotly."""

    if punto_inicial is None:
        return

    x0, y0 = punto_inicial

    # SymPy puede devolver Integer(0), Integer(1), Rational, Float, etc.
    # Plotly/Streamlit necesita tipos nativos de Python para convertirlos a JSON.
    try:
        x0 = float(sp.N(x0))
        y0 = float(sp.N(y0))
    except Exception:
        return

    figura.add_trace(
        go.Scatter(
            x=[x0],
            y=[y0],
            mode="markers",
            name="Condición inicial",
            marker=dict(
                size=12,
                color="#E76F51",
                line=dict(
                    width=2,
                    color="#FFFFFF",
                ),
            ),
            hovertemplate=(
                "x₀ = %{x:.4g}<br>"
                "y(x₀) = %{y:.4g}"
                "<extra></extra>"
            ),
        )
    )



def _evaluar_funcion_una_variable(
    expresion,
    inicio,
    fin,
    cantidad=600,
):
    """Evalúa una expresión simbólica de x y conserva discontinuidades."""

    # NUEVO: no intentar evaluar integrales simbólicas
    if expresion.has(sp.Integral):
        return None, None

    otras_variables = expresion.free_symbols - {x}

    if otras_variables:
        return None, None

    valores_x = np.linspace(
        inicio,
        fin,
        cantidad,
    )

    try:
        funcion = sp.lambdify(
            x,
            expresion,
            modules=["numpy"],
        )

        valores_y = funcion(valores_x)
        valores_y = np.asarray(
            valores_y,
            dtype=float,
        )

        if valores_y.ndim == 0:
            valores_y = np.full_like(
                valores_x,
                float(valores_y),
                dtype=float,
            )

        valores_y = np.where(
            np.isfinite(valores_y),
            valores_y,
            np.nan,
        )

    except Exception:
        return None, None

    return valores_x, valores_y



# ============================================================
# CAMPO ESCALAR E ISOCLINAS
# ============================================================

def crear_campo_escalar(
    expresion,
    x_min=-3,
    x_max=3,
    y_min=-3,
    y_max=3,
    titulo="CAMPO ESCALAR E ISOCLINAS · f(x,y)",
):
    """
    Visualiza f(x,y) como un campo escalar.

    Cada punto (x,y) recibe el valor f(x,y). Las curvas f(x,y)=c son
    isoclinas: sobre cada una la pendiente de dy/dx=f(x,y) es constante.
    """

    try:
        funcion = sp.lambdify(
            (x, y),
            sp.simplify(expresion),
            modules=["numpy"],
        )
    except Exception:
        return None

    valores_x = np.linspace(x_min, x_max, 180)
    valores_y = np.linspace(y_min, y_max, 180)
    malla_x, malla_y = np.meshgrid(valores_x, valores_y)

    try:
        valores = np.asarray(
            funcion(malla_x, malla_y),
            dtype=float,
        )
    except Exception:
        return None

    if valores.ndim == 0:
        valores = np.full_like(
            malla_x,
            float(valores),
            dtype=float,
        )

    valores = np.where(
        np.isfinite(valores),
        valores,
        np.nan,
    )

    finitos = valores[np.isfinite(valores)]
    if finitos.size == 0:
        return None

    limite = float(
        np.nanpercentile(
            np.abs(finitos),
            95,
        )
    )

    if not np.isfinite(limite) or limite <= 0:
        limite = max(
            1.0,
            float(np.nanmax(np.abs(finitos))),
        )

    valores_visual = np.clip(
        valores,
        -limite,
        limite,
    )

    figura = go.Figure(
        go.Contour(
            x=valores_x,
            y=valores_y,
            z=valores_visual,
            colorscale="RdBu",
            reversescale=True,
            zmid=0,
            contours=dict(
                coloring="heatmap",
                showlabels=True,
                labelfont=dict(size=11),
            ),
            line=dict(width=1),
            colorbar=dict(
                title="f(x,y)",
            ),
            hovertemplate=(
                "x = %{x:.4g}<br>"
                "y = %{y:.4g}<br>"
                "f(x,y) = %{z:.4g}"
                "<extra></extra>"
            ),
            name="Isoclinas f(x,y)=c",
        )
    )

    figura = aplicar_estilo_profesional(
        figura,
        titulo,
        "x",
        "y",
        altura=600,
    )

    figura.update_yaxes(
        scaleanchor="x",
        scaleratio=1,
    )

    return figura


# ============================================================
# VARIABLES SEPARABLES
# ============================================================


def crear_campo_pendientes(
    expresion,
    solucion=None,
    punto_inicial=None,
    x_min=-2,
    x_max=2,
    y_min=-4,
    y_max=4,
):
    """
    Gráfica propia del módulo VARIABLES SEPARABLES.

    Representa:
    - el campo de pendientes dy/dx = f(x,y),
    - la solución particular, si existe,
    - la condición inicial, si existe.

    No tiene relación con Lotka-Volterra.
    """

    try:
        funcion = sp.lambdify(
            (x, y),
            expresion,
            modules=["numpy"],
        )
    except Exception:
        return None

    valores_x = np.linspace(
        x_min,
        x_max,
        19,
    )

    valores_y = np.linspace(
        y_min,
        y_max,
        19,
    )

    campo_x = []
    campo_y = []

    longitud = (x_max - x_min) / 34

    for valor_x in valores_x:
        for valor_y in valores_y:
            try:
                pendiente = funcion(
                    valor_x,
                    valor_y,
                )

                pendiente = float(
                    np.asarray(pendiente)
                )

                if not np.isfinite(pendiente):
                    continue

                pendiente = np.clip(
                    pendiente,
                    -15,
                    15,
                )

                norma = np.sqrt(
                    1 + pendiente**2
                )

                dx = longitud / norma
                dy = longitud * pendiente / norma

                campo_x.extend(
                    [
                        valor_x - dx,
                        valor_x + dx,
                        None,
                    ]
                )

                campo_y.extend(
                    [
                        valor_y - dy,
                        valor_y + dy,
                        None,
                    ]
                )

            except Exception:
                continue

    figura = go.Figure()

    figura.add_trace(
        go.Scatter(
            x=campo_x,
            y=campo_y,
            mode="lines",
            name="Campo de pendientes",
            line=dict(
                width=1.2,
                color="#C4B5FD",
            ),
            hoverinfo="skip",
        )
    )

    if solucion is not None:
        try:
            if isinstance(solucion, (list, tuple)):
                solucion = solucion[0]

            expresion_solucion = _extraer_rhs(solucion)

            curva_x, curva_y = _evaluar_funcion_una_variable(
                expresion_solucion,
                x_min,
                x_max,
                cantidad=700,
            )

            if curva_x is not None:
                mascara = (
                    np.isfinite(curva_y)
                    & (curva_y >= y_min)
                    & (curva_y <= y_max)
                )

                figura.add_trace(
                    go.Scatter(
                        x=curva_x[mascara],
                        y=curva_y[mascara],
                        mode="lines",
                        name="Solución particular",
                        line=dict(
                            width=4,
                            color="#6D28D9",
                        ),
                        hovertemplate=(
                            "x = %{x:.4g}<br>"
                            "y(x) = %{y:.4g}"
                            "<extra></extra>"
                        ),
                    )
                )

        except Exception:
            pass

    _agregar_punto_inicial(
        figura,
        punto_inicial,
    )

    aplicar_estilo_profesional(
        figura,
        "VARIABLES SEPARABLES · CAMPO DE PENDIENTES Y SOLUCIÓN",
        "x · variable independiente",
        "y · variable dependiente",
    )

    figura.update_xaxes(
        range=[x_min, x_max],
    )

    figura.update_yaxes(
        range=[y_min, y_max],
    )

    return figura



def crear_grafica_familia(
    solucion,
    inicio=-5,
    fin=5,
    punto_inicial=None,
):
    """Representa una familia y(x,C) cuando existe una constante de integración."""

    if solucion is None:
        return None

    expresion = _extraer_rhs(solucion)

    constantes = sorted(
        [
            simbolo
            for simbolo in expresion.free_symbols
            if simbolo != x
        ],
        key=str,
    )

    if len(constantes) != 1:
        return None

    constante = constantes[0]

    figura = go.Figure()

    valores_constante = (-2, -1, 0, 1, 2)
    colores = (
        "#1D4ED8",
        "#2563EB",
        "#0F766E",
        "#60A5FA",
        "#93C5FD",
    )

    for valor, color in zip(
        valores_constante,
        colores,
    ):
        expresion_valor = sp.simplify(
            expresion.subs(
                constante,
                valor,
            )
        )

        valores_x, valores_y = _evaluar_funcion_una_variable(
            expresion_valor,
            inicio,
            fin,
            cantidad=600,
        )

        if valores_x is None:
            continue

        figura.add_trace(
            go.Scatter(
                x=valores_x,
                y=valores_y,
                mode="lines",
                name=f"{constante} = {valor}",
                line=dict(
                    width=3,
                    color=color,
                ),
                connectgaps=False,
                hovertemplate=(
                    "x = %{x:.4g}<br>"
                    "y(x) = %{y:.4g}"
                    "<extra></extra>"
                ),
            )
        )

    _agregar_punto_inicial(
        figura,
        punto_inicial,
    )

    return aplicar_estilo_profesional(
        figura,
        "FAMILIA DE SOLUCIONES DE LA ECUACIÓN",
        "x",
        "y(x)",
    )
# ============================================================
# ECUACIONES LINEALES DE PRIMER ORDEN
# ============================================================

def crear_grafica_solucion(
    solucion,
    inicio=-2,
    fin=2,
    punto_inicial=None,
    titulo="GRÁFICA DE LA SOLUCIÓN",
):
    """
    Genera la gráfica de una solución explícita y(x).
    """

    if solucion is None:
        return None

    try:
        expresion = _extraer_rhs(solucion)
    except Exception as e:
        print("ERROR al extraer RHS:", e)
        return None

    print("===================================")
    print("EXPRESIÓN A GRAFICAR:")
    print(expresion)
    print("===================================")

    # ---------------------------------------------------------
    # No intentar graficar integrales simbólicas
    # ---------------------------------------------------------
    try:
        if expresion.has(sp.Integral):
            print("La expresión contiene una Integral.")
            return None
    except Exception as e:
        print("Error verificando Integral:", e)
        return None

    # ---------------------------------------------------------
    # Evaluación numérica
    # ---------------------------------------------------------
    try:

        valores_x, valores_y = _evaluar_funcion_una_variable(
            expresion,
            inicio,
            fin,
            cantidad=700,
        )

    except Exception as e:

        print("ERROR evaluando función:")
        print(e)

        return None

    if valores_x is None or valores_y is None:

        print("No fue posible evaluar la función.")

        return None

    figura = go.Figure()

    figura.add_trace(
        go.Scatter(
            x=valores_x,
            y=valores_y,
            mode="lines",
            name="Solución",
            line=dict(
                width=4,
                color="#0F766E",
            ),
            connectgaps=False,
        )
    )

    _agregar_punto_inicial(
        figura,
        punto_inicial,
    )

    return aplicar_estilo_profesional(
        figura,
        titulo,
        "x",
        "y(x)",
    )
# ============================================================
# FACTOR INTEGRANTE
# ============================================================


def crear_grafica_factor_integrante(
    factor_integrante,
    inicio=-5,
    fin=5,
):
    """
    Representa μ(x), no la solución y(x).

    Esta gráfica permite que el módulo de Factor Integrante tenga una identidad
    visual propia y muestre cómo cambia la función que transforma la ecuación.
    """

    if factor_integrante is None:
        return None

    valores_x, valores_mu = _evaluar_funcion_una_variable(
        sp.simplify(factor_integrante),
        inicio,
        fin,
        cantidad=700,
    )

    if valores_x is None:
        return None

    figura = go.Figure()

    figura.add_trace(
        go.Scatter(
            x=valores_x,
            y=valores_mu,
            mode="lines",
            name="μ(x)",
            line=dict(
                width=4,
                color="#B45309",
            ),
            connectgaps=False,
            hovertemplate=(
                "x = %{x:.4g}<br>"
                "μ(x) = %{y:.4g}"
                "<extra></extra>"
            ),
        )
    )

    return aplicar_estilo_profesional(
        figura,
        "FACTOR INTEGRANTE · μ(x)",
        "x",
        "μ(x)",
    )
# ============================================================
# ECUACIONES EXACTAS / NO EXACTAS TRANSFORMADAS
# ============================================================

def crear_curvas_nivel(
    expresion,
    x_min=-6,
    x_max=6,
    y_min=-6,
    y_max=6,
    titulo="REPRESENTACIÓN GRÁFICA DE LA SOLUCIÓN",
):
    """
    Genera las curvas de nivel de una función potencial F(x,y).

    Se utiliza en:

    • Ecuaciones Exactas.
    • Ecuaciones No Exactas después de aplicar el factor integrante.

    Cada curva representa un valor diferente de la constante C en

        F(x,y)=C
    """

    valores_x = np.linspace(
        x_min,
        x_max,
        300,
    )

    valores_y = np.linspace(
        y_min,
        y_max,
        300,
    )

    malla_x, malla_y = np.meshgrid(
        valores_x,
        valores_y,
    )

    try:

        funcion = sp.lambdify(
            (x, y),
            expresion,
            modules=["numpy"],
        )

        valores = np.asarray(
            funcion(
                malla_x,
                malla_y,
            ),
            dtype=float,
        )

    except Exception as error:

        print("ERROR EN crear_curvas_nivel():")
        print(error)

        raise

    if valores.ndim == 0:

        valores = np.full_like(
            malla_x,
            float(valores),
            dtype=float,
        )

    valores = np.where(
        np.isfinite(valores),
        valores,
        np.nan,
    )

    if not np.any(np.isfinite(valores)):
        raise ValueError(
            "No fue posible evaluar la función potencial sobre la malla."
        )

    figura = go.Figure()

    figura.add_trace(

        go.Contour(

            x=valores_x,

            y=valores_y,

            z=valores,

            colorscale="Viridis",

            contours=dict(

                showlabels=True,

                labelfont=dict(
                    size=12,
                    color="black",
                ),

            ),

            line=dict(
                width=1.2,
            ),

            colorbar=dict(
                title="Constante C",
            ),

            hovertemplate=(
                "<b>Curva de nivel</b><br>"
                "x = %{x:.3f}<br>"
                "y = %{y:.3f}<br>"
                "F(x,y) = %{z:.3f}"
                "<extra></extra>"
            ),

            name="F(x,y)=C",

        )

    )

    figura = aplicar_estilo_profesional(

        figura,

        titulo,

        "Variable x",

        "Variable y",

        altura=650,

    )

    figura.update_xaxes(

        range=[x_min, x_max],

        zeroline=True,

    )

    figura.update_yaxes(

        range=[y_min, y_max],

        zeroline=True,

        scaleanchor="x",

        scaleratio=1,

    )

    figura.add_annotation(

        text="Cada curva representa un valor diferente de la constante C.",

        xref="paper",

        yref="paper",

        x=0,

        y=-0.15,

        showarrow=False,

        font=dict(size=13),

    )

    return figura
# ============================================================
# ECUACIONES NO EXACTAS
# ============================================================
def crear_curvas_nivel_no_exacta(
    potencial,
    x_min=-5,
    x_max=5,
    y_min=-5,
    y_max=5,
):
    """
    Genera la representación gráfica de una ecuación diferencial
    no exacta después de aplicar el factor integrante.

    Representa las curvas de nivel:

        F(x,y) = C
    """

    # ==========================================================
    # 1. VALIDAR POTENCIAL
    # ==========================================================

    if potencial is None:
        return None

    try:
        potencial = sp.sympify(potencial)
    except Exception:
        return None

    # ==========================================================
    # 2. CONVERTIR A FUNCIÓN NUMÉRICA
    # ==========================================================

    try:
        funcion_numerica = sp.lambdify(
            (x, y),
            potencial,
            modules=["numpy"],
        )
    except Exception:
        return None

    # ==========================================================
    # 3. CREAR MALLA NUMÉRICA
    # ==========================================================

    try:
        valores_x = np.linspace(
            x_min,
            x_max,
            250,
        )

        valores_y = np.linspace(
            y_min,
            y_max,
            250,
        )

        X, Y = np.meshgrid(
            valores_x,
            valores_y,
        )

        with np.errstate(
            divide="ignore",
            invalid="ignore",
            over="ignore",
        ):
            Z = funcion_numerica(X, Y)

        Z = np.asarray(
            Z,
            dtype=float,
        )

    except Exception:
        return None

    # ==========================================================
    # 4. VALIDAR RESULTADOS
    # ==========================================================

    if Z.ndim == 0:
        Z = np.full_like(
            X,
            float(Z),
            dtype=float,
        )

    elif Z.shape != X.shape:
        try:
            Z = np.broadcast_to(
                Z,
                X.shape,
            ).astype(float)
        except Exception:
            return None

    Z[~np.isfinite(Z)] = np.nan

    valores_validos = Z[
        np.isfinite(Z)
    ]

    if valores_validos.size == 0:
        return None

    # ==========================================================
    # 5. DETERMINAR NIVELES REPRESENTATIVOS
    # ==========================================================

    try:
        limite_inferior = np.nanpercentile(
            valores_validos,
            5,
        )

        limite_superior = np.nanpercentile(
            valores_validos,
            95,
        )

        if np.isclose(
            limite_inferior,
            limite_superior,
        ):
            limite_inferior = np.nanmin(
                valores_validos
            )

            limite_superior = np.nanmax(
                valores_validos
            )

    except Exception:
        return None

    if not np.isfinite(limite_inferior):
        return None

    if not np.isfinite(limite_superior):
        return None

    if np.isclose(
        limite_inferior,
        limite_superior,
    ):
        return None

    # ==========================================================
    # 6. CREAR GRÁFICA
    # ==========================================================

    figura = go.Figure()

    figura.add_trace(
        go.Contour(
            x=valores_x,
            y=valores_y,
            z=Z,
            contours=dict(
                start=float(limite_inferior),
                end=float(limite_superior),
                size=float(
                    (limite_superior - limite_inferior) / 10
                ),
                coloring="lines",
                showlabels=True,
            ),
            line=dict(
                width=2,
            ),
            colorbar=dict(
                title="C",
            ),
            hovertemplate=(
                "x=%{x:.3f}<br>"
                "y=%{y:.3f}<br>"
                "F(x,y)=%{z:.3f}"
                "<extra></extra>"
            ),
        )
    )

    # ==========================================================
    # 7. EJES DE REFERENCIA
    # ==========================================================

    figura.add_hline(
        y=0,
        line_width=1,
        line_dash="dash",
    )

    figura.add_vline(
        x=0,
        line_width=1,
        line_dash="dash",
    )

    # ==========================================================
    # 8. CONFIGURACIÓN
    # ==========================================================

    figura.update_layout(
        title={
            "text": (
                "SOLUCIÓN DE LA ECUACIÓN NO EXACTA"
                "<br>"
                "<sup>"
                "Curvas de nivel F(x,y)=C después de aplicar "
                "el factor integrante"
                "</sup>"
            ),
            "x": 0.5,
            "xanchor": "center",
        },
        xaxis_title="Variable x",
        yaxis_title="Variable y",
        height=650,
        margin=dict(
            l=60,
            r=60,
            t=100,
            b=60,
        ),
    )

    figura.update_xaxes(
        range=[
            x_min,
            x_max,
        ],
        zeroline=True,
    )

    figura.update_yaxes(
        range=[
            y_min,
            y_max,
        ],
        zeroline=True,
        scaleanchor="x",
        scaleratio=1,
    )

    return figura
# ============================================================
# SYMPY
# ============================================================


def crear_grafica_sympy(
    expresion,
    inicio=-5,
    fin=5,
):
    """
    Gráfica propia del laboratorio SymPy.

    Dibuja exactamente la expresión ingresada por el estudiante y marca sus
    raíces reales cuando pueden obtenerse de forma directa.
    """

    if expresion is None:
        return None

    expresion = sp.simplify(
        _extraer_rhs(expresion)
    )

    valores_x, valores_y = _evaluar_funcion_una_variable(
        expresion,
        inicio,
        fin,
        cantidad=800,
    )

    if valores_x is None:
        return None

    figura = go.Figure()

    figura.add_trace(
        go.Scatter(
            x=valores_x,
            y=valores_y,
            mode="lines",
            name="f(x)",
            line=dict(
                width=4,
                color="#7C3AED",
            ),
            connectgaps=False,
            hovertemplate=(
                "x = %{x:.4g}<br>"
                "f(x) = %{y:.4g}"
                "<extra></extra>"
            ),
        )
    )

    try:
        raices = sp.solve(
            sp.Eq(
                expresion,
                0,
            ),
            x,
        )

        raices_reales = []

        for raiz in raices:
            if raiz.is_real is True:
                valor = float(sp.N(raiz))
                if inicio <= valor <= fin:
                    raices_reales.append(valor)

        if raices_reales:
            figura.add_trace(
                go.Scatter(
                    x=raices_reales,
                    y=[0.0] * len(raices_reales),
                    mode="markers",
                    name="Raíces reales",
                    marker=dict(
                        size=10,
                        color="#DC2626",
                        symbol="x",
                    ),
                    hovertemplate=(
                        "Raíz x = %{x:.4g}"
                        "<extra></extra>"
                    ),
                )
            )

    except Exception:
        pass

    return aplicar_estilo_profesional(
        figura,
        "SYMPY · GRÁFICA DE LA EXPRESIÓN INGRESADA",
        "x",
        "f(x)",
    )


# ============================================================
# PRUEBAS NUMÉRICAS / NUMPY
# ============================================================


def crear_grafica_numerica(
    valores_x,
    valores_y,
    titulo="NUMPY · EVALUACIÓN NUMÉRICA",
):
    """
    Gráfica propia del módulo NumPy.

    Muestra explícitamente los puntos calculados y los une para visualizar la
    tendencia. No es una gráfica simbólica y no tiene relación con Lotka.
    """

    try:
        valores_x = np.asarray(
            valores_x,
            dtype=float,
        )

        valores_y = np.asarray(
            valores_y,
            dtype=float,
        )

    except Exception:
        return None

    if valores_x.size == 0 or valores_y.size == 0:
        return None

    mascara = (
        np.isfinite(valores_x)
        & np.isfinite(valores_y)
    )

    valores_x = valores_x[mascara]
    valores_y = valores_y[mascara]

    if valores_x.size == 0:
        return None

    figura = go.Figure()

    figura.add_trace(
        go.Scatter(
            x=valores_x,
            y=valores_y,
            mode="lines+markers",
            name="Valores calculados con NumPy",
            line=dict(
                width=2.5,
                color="#0284C7",
            ),
            marker=dict(
                size=7,
                color="#0EA5E9",
                line=dict(
                    width=1,
                    color="#FFFFFF",
                ),
            ),
            hovertemplate=(
                "xᵢ = %{x:.6g}<br>"
                "yᵢ = %{y:.6g}"
                "<extra></extra>"
            ),
        )
    )

    return aplicar_estilo_profesional(
        figura,
        titulo,
        "xᵢ · valores de la malla numérica",
        "yᵢ · valores evaluados",
    )


def crear_grafica_comparacion_lotka(escenario_base, escenario_alternativo, etiqueta):
    """Compara dos simulaciones calculadas con el mismo conjunto de ejes."""
    figura, eje = plt.subplots(figsize=(11, 6))
    eje.plot(
        escenario_base["tiempo"],
        escenario_base["presas"],
        color="#0F766E",
        linestyle="-",
        label="Presas · escenario base",
    )
    eje.plot(
        escenario_base["tiempo"],
        escenario_base["depredadores"],
        color="#B45309",
        linestyle="-",
        label="Depredadores · escenario base",
    )
    eje.plot(
        escenario_alternativo["tiempo"],
        escenario_alternativo["presas"],
        color="#0F766E",
        linestyle="--",
        label="Presas · escenario alternativo",
    )
    eje.plot(
        escenario_alternativo["tiempo"],
        escenario_alternativo["depredadores"],
        color="#B45309",
        linestyle="--",
        label="Depredadores · escenario alternativo",
    )
    eje.set_title(f"Comparación de escenarios Lotka–Volterra: {etiqueta}")
    eje.set_xlabel("Tiempo (unidades del modelo)")
    eje.set_ylabel("Población (individuos)")
    eje.grid(True, alpha=0.25)
    eje.legend()
    figura.tight_layout()
    return figura


# ============================================================
# LOTKA-VOLTERRA
# ESTAS FUNCIONES SON EXCLUSIVAS DEL MÓDULO LOTKA-VOLTERRA.
# ============================================================


def crear_grafica_lotka_volterra(
    tiempo,
    presas,
    depredadores,
):
    """Genera con Matplotlib las series numéricas del modelo."""
    tiempo = np.asarray(tiempo, dtype=float)
    presas = np.asarray(presas, dtype=float)
    depredadores = np.asarray(depredadores, dtype=float)
    if (
        tiempo.ndim != 1
        or presas.shape != tiempo.shape
        or depredadores.shape != tiempo.shape
        or tiempo.size == 0
        or not np.all(np.isfinite(tiempo))
        or not np.all(np.isfinite(presas))
        or not np.all(np.isfinite(depredadores))
    ):
        raise ValueError("Las series del modelo deben tener la misma longitud y valores finitos.")

    figura, eje = plt.subplots(figsize=(10, 5))
    eje.plot(tiempo, presas, color="#4F46E5", linewidth=2.5, label="Presas")
    eje.plot(
        tiempo,
        depredadores,
        color="#E76F51",
        linewidth=2.5,
        label="Depredadores",
    )
    eje.set_title("Lotka–Volterra · población respecto al tiempo")
    eje.set_xlabel("Tiempo (unidades del modelo)")
    eje.set_ylabel("Población (individuos)")
    eje.grid(True, alpha=0.3)
    eje.legend()
    figura.tight_layout()
    return figura


def crear_plano_fase_lotka(
    presas,
    depredadores,
):
    """Representa con Matplotlib la trayectoria numérica en el plano de fase."""
    presas = np.asarray(presas, dtype=float)
    depredadores = np.asarray(depredadores, dtype=float)
    if (
        presas.ndim != 1
        or depredadores.shape != presas.shape
        or presas.size == 0
        or not np.all(np.isfinite(presas))
        or not np.all(np.isfinite(depredadores))
    ):
        raise ValueError("Las poblaciones del plano de fase deben ser series finitas compatibles.")

    figura, eje = plt.subplots(figsize=(7, 5))
    eje.plot(
        presas,
        depredadores,
        color="#7B4AA3",
        linewidth=2.5,
        label="Trayectoria poblacional",
    )
    eje.scatter(
        [presas[0]],
        [depredadores[0]],
        color="#0F766E",
        marker="o",
        zorder=3,
        label="Estado inicial",
    )
    eje.scatter(
        [presas[-1]],
        [depredadores[-1]],
        color="#E76F51",
        marker="X",
        zorder=3,
        label="Estado final",
    )
    eje.set_title("Lotka–Volterra · diagrama de fase")
    eje.set_xlabel("Población de presas (individuos)")
    eje.set_ylabel("Población de depredadores (individuos)")
    eje.grid(True, alpha=0.3)
    eje.legend()
    figura.tight_layout()
    return figura


def crear_grafica_lineal(
    solucion,
    inicio=-5,
    fin=5,
    punto_inicial=None,
):
    """Gráfica específica para ecuaciones lineales."""

    return crear_grafica_solucion(
        solucion=solucion,
        inicio=inicio,
        fin=fin,
        punto_inicial=punto_inicial,
        titulo="ECUACIÓN LINEAL · SOLUCIÓN",
    )