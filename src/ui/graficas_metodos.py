
import numpy as np
import streamlit as st
import sympy as sp
import matplotlib.pyplot as plt

from src.core.parser import x, y


def _expresion_solucion(solucion):
    """Extrae el lado derecho de una igualdad o convierte la expresión."""
    return solucion.rhs if isinstance(solucion, sp.Equality) else sp.sympify(solucion)


def _validar_intervalo(inicio, fin, cantidad=700):
    """Comprueba que el intervalo y la cantidad de puntos sean válidos."""
    try:
        inicio = float(inicio)
        fin = float(fin)
        cantidad = int(cantidad)
    except (TypeError, ValueError, OverflowError):
        return None

    if not np.isfinite(inicio) or not np.isfinite(fin):
        return None

    if inicio >= fin or cantidad < 2:
        return None

    return inicio, fin, cantidad


def _convertir_a_arreglo(resultado, forma):
    """Convierte un resultado numérico en un arreglo de la forma indicada."""
    valores = np.asarray(resultado, dtype=float)

    if valores.shape == ():
        valores = np.full(forma, float(valores))
    else:
        valores = np.broadcast_to(valores, forma).astype(float, copy=True)

    valores[~np.isfinite(valores)] = np.nan
    return valores


def _evaluar_expresion_x(expresion, inicio, fin, cantidad=700):
    """Evalúa una expresión simbólica en un intervalo de x."""
    intervalo = _validar_intervalo(inicio, fin, cantidad)

    if intervalo is None:
        return None, None

    inicio, fin, cantidad = intervalo

    try:
        expresion = sp.sympify(expresion)
    except (sp.SympifyError, TypeError, ValueError):
        return None, None

    # No se pueden representar expresiones que tengan integrales pendientes.
    if expresion.has(sp.Integral):
        return None, None

    # La expresión debe depender únicamente de x.
    if expresion.free_symbols.difference({x}):
        return None, None

    try:
        valores_x = np.linspace(inicio, fin, cantidad)
        funcion = sp.lambdify(x, expresion, modules=["numpy"])

        with np.errstate(all="ignore"):
            resultado = funcion(valores_x)

        valores_y = _convertir_a_arreglo(resultado, valores_x.shape)

    except (
        NameError,
        NotImplementedError,
        OverflowError,
        TypeError,
        ValueError,
        ZeroDivisionError,
        AttributeError,
    ):
        return None, None

    # Identificar posibles singularidades por denominadores.
    try:
        denominador = sp.denom(sp.together(expresion))

        if denominador != 1:
            dominio = sp.Interval(min(inicio, fin), max(inicio, fin))

            try:
                raices = sp.solveset(
                    denominador,
                    x,
                    domain=dominio,
                )

                if not isinstance(raices, sp.FiniteSet):
                    raices = sp.solve(denominador, x)

            except (
                NotImplementedError,
                TypeError,
                ValueError,
                sp.PolynomialError,
            ):
                raices = []

            paso = abs(valores_x[1] - valores_x[0])

            for raiz in raices:
                try:
                    if raiz.free_symbols:
                        continue

                    numerica = complex(sp.N(raiz))

                    if (
                        abs(numerica.imag) < 1e-10
                        and inicio <= numerica.real <= fin
                    ):
                        mascara = (
                            np.abs(valores_x - numerica.real)
                            <= paso * 0.75
                        )
                        valores_y[mascara] = np.nan

                except (
                    TypeError,
                    ValueError,
                    OverflowError,
                    AttributeError,
                ):
                    continue

    except (
        TypeError,
        ValueError,
        AttributeError,
        NotImplementedError,
    ):
        pass

    return valores_x, valores_y


def crear_grafica_solucion_metodo(
    solucion,
    inicio=-5,
    fin=5,
    punto_inicial=None,
    titulo="Solución de la ecuación diferencial",
):
    """Genera la gráfica de una solución particular."""
    if solucion is None:
        return None

    try:
        expresion = _expresion_solucion(solucion)

        valores_x, valores_y = _evaluar_expresion_x(
            expresion,
            inicio,
            fin,
        )

    except (sp.SympifyError, TypeError, ValueError):
        return None

    if valores_x is None or valores_y is None:
        return None

    if not np.isfinite(valores_y).any():
        return None

    figura = None

    try:
        figura, eje = plt.subplots(figsize=(8, 4.5))

        eje.plot(
            valores_x,
            valores_y,
            label="y(x)",
            color="#2563EB",
            linewidth=2,
        )

        if punto_inicial is not None:
            try:
                x0 = float(punto_inicial[0])
                y0 = float(punto_inicial[1])

                if np.isfinite(x0) and np.isfinite(y0):
                    eje.scatter(
                        [x0],
                        [y0],
                        label="Condición inicial",
                        color="#E76F51",
                        zorder=3,
                    )

            except (
                TypeError,
                ValueError,
                IndexError,
                OverflowError,
            ):
                pass

        eje.set_title(titulo)
        eje.set_xlabel("x")
        eje.set_ylabel("y(x)")
        eje.grid(True, alpha=0.3)
        eje.legend()

        figura.tight_layout()
        return figura

    except Exception:
        if figura is not None:
            plt.close(figura)
        return None


def crear_grafica_familia_metodo(solucion, inicio=-5, fin=5):
    """Genera una gráfica de una familia de soluciones."""
    if solucion is None:
        return None

    try:
        expresion = _expresion_solucion(solucion)

        constantes = sorted(
            expresion.free_symbols.difference({x}),
            key=str,
        )

        if len(constantes) != 1:
            return None

    except (sp.SympifyError, TypeError, ValueError):
        return None

    figura = None

    try:
        figura, eje = plt.subplots(figsize=(8, 4.5))
        constante = constantes[0]

        for valor in (-2, -1, 0, 1, 2):
            expresion_valor = sp.simplify(
                expresion.subs(constante, valor)
            )

            valores_x, valores_y = _evaluar_expresion_x(
                expresion_valor,
                inicio,
                fin,
            )

            if (
                valores_x is not None
                and valores_y is not None
                and np.isfinite(valores_y).any()
            ):
                eje.plot(
                    valores_x,
                    valores_y,
                    label=f"{constante} = {valor}",
                )

        if not eje.lines:
            plt.close(figura)
            return None

        eje.set_title("Familia de soluciones")
        eje.set_xlabel("x")
        eje.set_ylabel("y(x)")
        eje.grid(True, alpha=0.3)
        eje.legend()

        figura.tight_layout()
        return figura

    except Exception:
        if figura is not None:
            plt.close(figura)
        return None


def crear_grafica_factor_metodo(factor, inicio=-5, fin=5):
    """Genera la gráfica del factor integrante μ(x)."""
    if factor is None:
        return None

    try:
        figura = crear_grafica_solucion_metodo(
            sp.Eq(sp.Function("mu")(x), sp.sympify(factor)),
            inicio,
            fin,
            titulo="Factor integrante μ(x)",
        )

        if figura is not None:
            eje = figura.axes[0]
            eje.set_ylabel("μ(x)")
            eje.lines[0].set_label("μ(x)")
            eje.legend()

        return figura

    except (sp.SympifyError, TypeError, ValueError):
        return None


def crear_curvas_nivel_metodo(
    expresion,
    x_min=-5,
    x_max=5,
    y_min=-5,
    y_max=5,
    titulo="Curvas de nivel de la función potencial",
):
    """Genera las curvas de nivel de una función de dos variables."""
    if expresion is None:
        return None

    try:
        expresion = sp.sympify(expresion)

        if expresion.has(sp.Integral):
            return None

        if expresion.free_symbols.difference({x, y}):
            return None

        x_min = float(x_min)
        x_max = float(x_max)
        y_min = float(y_min)
        y_max = float(y_max)

        if not all(
            np.isfinite(valor)
            for valor in (x_min, x_max, y_min, y_max)
        ):
            return None

        if x_min >= x_max or y_min >= y_max:
            return None

    except (sp.SympifyError, TypeError, ValueError, OverflowError):
        return None

    figura = None

    try:
        valores_x = np.linspace(x_min, x_max, 240)
        valores_y = np.linspace(y_min, y_max, 240)

        malla_x, malla_y = np.meshgrid(
            valores_x,
            valores_y,
        )

        funcion = sp.lambdify(
            (x, y),
            expresion,
            modules=["numpy"],
        )

        with np.errstate(all="ignore"):
            resultado = funcion(malla_x, malla_y)

        valores = _convertir_a_arreglo(
            resultado,
            malla_x.shape,
        )

        finitos = valores[np.isfinite(valores)]

        if finitos.size == 0:
            return None

        minimo = np.nanmin(finitos)
        maximo = np.nanmax(finitos)

        if np.isclose(minimo, maximo):
            return None

        niveles = np.linspace(
            np.nanpercentile(finitos, 5),
            np.nanpercentile(finitos, 95),
            9,
        )

        if niveles[0] >= niveles[-1]:
            return None

        figura, eje = plt.subplots(figsize=(7, 6))

        curvas = eje.contour(
            malla_x,
            malla_y,
            valores,
            levels=niveles,
            cmap="viridis",
        )

        eje.clabel(
            curvas,
            inline=True,
            fontsize=8,
        )

        eje.set_title(titulo)
        eje.set_xlabel("x")
        eje.set_ylabel("y")
        eje.grid(True, alpha=0.25)

        figura.tight_layout()
        return figura

    except (
        NameError,
        NotImplementedError,
        OverflowError,
        TypeError,
        ValueError,
        ZeroDivisionError,
        AttributeError,
    ):
        if figura is not None:
            plt.close(figura)
        return None


def mostrar_grafica_metodo(figura, explicacion):
    """Muestra una gráfica o informa cuando no pudo generarse."""
    if figura is None:
        st.info(
            "No fue posible evaluar una gráfica real y finita en el "
            "intervalo seleccionado. Comprueba si hay integrales sin "
            "evaluar, singularidades o restricciones de dominio."
        )
        return

    try:
        st.pyplot(
            figura,
            width="stretch",
            clear_figure=True,
        )
        st.info(explicacion)

    finally:
        plt.close(figura)


# ============================================================
# GRÁFICAS DE LOS EJEMPLOS FIJOS EN CACHÉ (imagen PNG)
# ============================================================

def _figura_a_png(figura):
    """Convierte una figura de Matplotlib en bytes PNG y la cierra."""
    if figura is None:
        return None
    import io
    try:
        buffer = io.BytesIO()
        figura.savefig(buffer, format="png", dpi=150, bbox_inches="tight")
        return buffer.getvalue()
    finally:
        plt.close(figura)


# La expresión se pasa a la caché como texto srepr (representación exacta
# de SymPy, incluye las suposiciones de los símbolos) porque Streamlit no
# puede calcular el hash de los objetos de SymPy.

@st.cache_data(show_spinner=False, max_entries=64)
def _png_solucion_cache(srepr_expresion, args, kwargs):
    expresion = sp.sympify(srepr_expresion)
    return _figura_a_png(
        crear_grafica_solucion_metodo(expresion, *args, **dict(kwargs))
    )


@st.cache_data(show_spinner=False, max_entries=64)
def _png_curvas_cache(srepr_expresion, args, kwargs):
    expresion = sp.sympify(srepr_expresion)
    return _figura_a_png(
        crear_curvas_nivel_metodo(expresion, *args, **dict(kwargs))
    )


def png_solucion_metodo(expresion, *args, **kwargs):
    return _png_solucion_cache(sp.srepr(expresion), args,
                               tuple(sorted(kwargs.items())))


def png_curvas_nivel_metodo(expresion, *args, **kwargs):
    return _png_curvas_cache(sp.srepr(expresion), args,
                             tuple(sorted(kwargs.items())))


def mostrar_png_metodo(png, explicacion):
    """Muestra una gráfica ya renderizada o informa que no pudo generarse."""
    if png is None:
        mostrar_grafica_metodo(None, explicacion)
        return
    st.image(png, width="stretch")
    st.info(explicacion)
