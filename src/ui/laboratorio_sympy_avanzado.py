# src/ui/laboratorio_sympy_avanzado.py

import re

import numpy as np
import plotly.graph_objects as go
import streamlit as st
import sympy as sp


def render_laboratorio_edo_sympy():
    """Laboratorio para resolver y graficar EDO de primer orden y'=f(x,y)."""

    st.write(
        "Escribe el lado derecho de una ecuación diferencial de primer orden "
        "en la forma y' = f(x,y). VanessaEDO intentará encontrar una solución "
        "simbólica y representarla gráficamente cuando sea posible."
    )

    x = sp.symbols("x", real=True)
    y = sp.Function("y")
    variable_y = y(x)

    funciones = {
        "x": x,
        "y": variable_y,
        "sin": sp.sin,
        "cos": sp.cos,
        "tan": sp.tan,
        "exp": sp.exp,
        "sqrt": sp.sqrt,
        "log": sp.log,
        "ln": sp.log,
        "pi": sp.pi,
        "E": sp.E,
    }

    st.caption(
        "Ejemplos: x*y, x + y, -2*y + x, sin(x), "
        "y*(1-y), exp(-x)."
    )

    lado_derecho = st.text_input(
        "Introduce f(x,y) para y' = f(x,y)",
        value="x*y",
        key="sympy_edo_rhs",
        help="Escribe multiplicaciones explícitas, por ejemplo x*y.",
    )

    usar_condicion = st.checkbox(
        "Usar condición inicial y(x₀) = y₀",
        value=False,
        key="sympy_edo_usar_ics",
    )

    col1, col2 = st.columns(2)

    with col1:
        x0 = st.number_input(
            "Valor de x₀",
            value=0.0,
            step=0.5,
            key="sympy_edo_x0",
            disabled=not usar_condicion,
        )

    with col2:
        y0 = st.number_input(
            "Valor de y₀",
            value=1.0,
            step=0.5,
            key="sympy_edo_y0",
            disabled=not usar_condicion,
        )

    xmin, xmax = st.columns(2)

    with xmin:
        inicio = st.number_input(
            "Inicio del intervalo x",
            value=-5.0,
            step=1.0,
            key="sympy_edo_inicio",
        )

    with xmax:
        final = st.number_input(
            "Final del intervalo x",
            value=5.0,
            step=1.0,
            key="sympy_edo_final",
        )

    if st.button(
        "RESOLVER Y GRAFICAR EDO",
        type="primary",
        key="sympy_edo_resolver",
    ):
        try:
            texto = lado_derecho.strip()

            if not texto:
                st.warning("Escribe una expresión para f(x,y).")
                return

            # Limita los caracteres aceptados antes de interpretar la entrada.
            # No convierte texto arbitrario en código Python.
            if (
                not re.fullmatch(r"[A-Za-z0-9_+\-*/().,\s]+", texto)
                or "__" in texto
                or "." in texto and "..." in texto
            ):
                st.error(
                    "La expresión contiene caracteres no admitidos. "
                    "Utiliza variables, números, operadores y funciones "
                    "matemáticas como sin, cos, exp, sqrt y log."
                )
                return

            rhs = sp.sympify(texto, locals=funciones)

            simbolos_permitidos = {x, variable_y}
            if not rhs.free_symbols.issubset(simbolos_permitidos):
                st.error(
                    "Solo se admiten las variables x e y(x) en este laboratorio."
                )
                return

            if inicio >= final:
                st.error(
                    "El inicio del intervalo debe ser menor que el final."
                )
                return

            ecuacion = sp.Eq(sp.diff(variable_y, x), rhs)

            st.subheader("1. Ecuación interpretada")
            st.latex(sp.latex(ecuacion))

            st.subheader("2. Método simbólico")
            st.write(
                "SymPy intentará resolver la ecuación diferencial. "
                "El método que encuentre depende de la forma de la ecuación."
            )

            if usar_condicion:
                solucion = sp.dsolve(
                    ecuacion,
                    variable_y,
                    ics={variable_y.subs(x, x0): y0},
                )
            else:
                solucion = sp.dsolve(ecuacion, variable_y)

            st.subheader("3. Solución obtenida")
            st.latex(sp.latex(solucion))

            expresion_solucion = solucion.rhs

            # Comprobación simbólica de y' = f(x,y), si la sustitución
            # y(x) en el lado derecho se puede simplificar.
            residuo = sp.simplify(
                sp.diff(expresion_solucion, x)
                - rhs.subs(variable_y, expresion_solucion)
            )

            st.subheader("4. Verificación")
            if residuo == 0:
                st.success(
                    "La sustitución simbólica produce residuo cero."
                )
            else:
                st.info(
                    "No se pudo confirmar automáticamente que el residuo "
                    "sea cero. Revisa la solución y las condiciones del problema."
                )
                st.latex(r"\text{Residuo} = " + sp.latex(residuo))

            st.subheader("5. Representación gráfica")

            # Para graficar, necesitamos una función numérica evaluable.
            # Si la solución general contiene constantes C1, C2, etc.,
            # se muestran algunas curvas representativas.
            constantes = sorted(
                [
                    simbolo
                    for simbolo in expresion_solucion.free_symbols
                    if simbolo.name.startswith("C")
                ],
                key=lambda simbolo: simbolo.name,
            )

            valores_x = np.linspace(float(inicio), float(final), 500)
            figura = go.Figure()
            curvas_agregadas = 0

            if constantes and not usar_condicion:
                primera_constante = constantes[0]

                for valor_constante in (-2, 0, 2):
                    expresion_curva = expresion_solucion.subs(
                        primera_constante, valor_constante
                    )

                    # Si quedan otras constantes, no es una curva concreta.
                    if any(c in expresion_curva.free_symbols for c in constantes[1:]):
                        continue

                    funcion_num = sp.lambdify(x, expresion_curva, modules=["numpy"])

                    try:
                        valores_y = np.asarray(
                            funcion_num(valores_x), dtype=float
                        )
                        if valores_y.ndim == 0:
                            valores_y = np.full_like(valores_x, float(valores_y))

                        valores_y = np.broadcast_to(
                            valores_y, valores_x.shape
                        ).astype(float)

                        valores_y[~np.isfinite(valores_y)] = np.nan

                        figura.add_trace(
                            go.Scatter(
                                x=valores_x,
                                y=valores_y,
                                mode="lines",
                                name=f"{primera_constante} = {valor_constante}",
                            )
                        )
                        curvas_agregadas += 1
                    except (TypeError, ValueError, OverflowError):
                        continue

            else:
                funcion_num = sp.lambdify(
                    x, expresion_solucion, modules=["numpy"]
                )

                try:
                    valores_y = np.asarray(
                        funcion_num(valores_x), dtype=float
                    )

                    if valores_y.ndim == 0:
                        valores_y = np.full_like(valores_x, float(valores_y))

                    valores_y = np.broadcast_to(
                        valores_y, valores_x.shape
                    ).astype(float)
                    valores_y[~np.isfinite(valores_y)] = np.nan

                    figura.add_trace(
                        go.Scatter(
                            x=valores_x,
                            y=valores_y,
                            mode="lines",
                            name="Solución",
                        )
                    )
                    curvas_agregadas += 1

                    if usar_condicion:
                        figura.add_trace(
                            go.Scatter(
                                x=[float(x0)],
                                y=[float(y0)],
                                mode="markers",
                                name="Condición inicial",
                                marker={"size": 10},
                            )
                        )

                except (TypeError, ValueError, OverflowError):
                    pass

            if curvas_agregadas:
                figura.update_layout(
                    title="Solución de la ecuación diferencial",
                    xaxis_title="x",
                    yaxis_title="y(x)",
                    template="plotly_white",
                    legend_title="Curvas",
                )
                st.plotly_chart(
                    figura,
                    width="stretch",
                    key="sympy_edo_grafica",
                )
                if constantes and not usar_condicion:
                    st.caption(
                        "Se muestran curvas representativas de la familia "
                        "de soluciones. Los valores elegidos para las "
                        "constantes son ilustrativos."
                    )
            else:
                st.info(
                    "SymPy devolvió una solución, pero no fue posible "
                    "evaluarla numéricamente para generar una gráfica. "
                    "Puede ser una solución implícita, especial o no evaluable "
                    "en el intervalo seleccionado."
                )

        except Exception as error:
            st.error(
                "No fue posible resolver esta ecuación con el laboratorio "
                "actual. Puede que la ecuación requiera otro método, que "
                "la entrada tenga errores o que SymPy no encuentre una "
                "solución simbólica cerrada."
            )
            with st.expander("Detalles técnicos"):
                st.code(str(error))