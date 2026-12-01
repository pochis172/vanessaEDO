"""
Ejemplos resueltos paso a paso (sección D) de los métodos.

Cada ejemplo se calcula con el motor del método correspondiente;
ningún resultado intermedio está escrito a mano. Las funciones
pasos_* son lógica pura (sin Streamlit) y se prueban por separado.

Estructura de cada ejemplo:
    1. Enunciado          5. Operaciones
    2. Identificación     6. Integración / derivación
    3. Fórmula            7. Resultado
    4. Sustitución        8. Interpretación
                          9. Verificación
"""

import pandas as pd
import sympy as sp
import streamlit as st

from src.core.parser import x, y
from src.metodos.exactas import resolver_exacta
from src.metodos.lineales import resolver_lineal
from src.metodos.no_exactas import resolver_no_exacta
from src.metodos.variables_separables import resolver_separable
from src.numerico.evaluador_numpy import evaluar_solucion
from src.ui.graficas_metodos import (
    mostrar_png_metodo,
    png_curvas_nivel_metodo,
    png_solucion_metodo,
    crear_curvas_nivel_metodo,
    crear_grafica_solucion_metodo,
    mostrar_grafica_metodo,
)


C = sp.Symbol("C")


# ============================================================
# LÓGICA PURA
# ============================================================

def pasos_lineal(texto, x0, y0, enfoque="lineal"):
    """
    Calcula todos los pasos intermedios de una ecuación lineal con el
    motor del módulo que la muestra (lineales o factor integrante).
    """
    if enfoque == "factor":
        from src.metodos.motor_factor_integrante import (
            resolver_factor_integrante as motor,
        )
    else:
        motor = resolver_lineal
    r = motor(texto, True, x0, y0)

    P, Q = r["P"], r["Q"]
    mu = r["factor_integrante"]
    integral_P = sp.simplify(sp.integrate(P, x))
    mu_Q = sp.simplify(mu * Q)
    integral_mu_Q = sp.simplify(r["integral"])
    particular = r["solucion_particular"].rhs

    residuo = sp.simplify(sp.diff(particular, x) + P * particular - Q)
    valor_inicial = sp.simplify(particular.subs(x, x0))

    return {
        "P": P,
        "Q": Q,
        "integral_P": integral_P,
        "mu": mu,
        "mu_Q": mu_Q,
        "integral_mu_Q": integral_mu_Q,
        "general": r["solucion_general"],
        "constante": r["constante"],
        "particular": r["solucion_particular"],
        "residuo": residuo,
        "valor_inicial": valor_inicial,
        "verificada": residuo == 0 and sp.simplify(valor_inicial - y0) == 0,
        "x0": sp.nsimplify(x0),
        "y0": sp.nsimplify(y0),
    }


def pasos_exacta(texto):
    """Calcula los siete pasos del método de ecuaciones exactas."""
    r = resolver_exacta(texto)

    if not r["es_exacta"]:
        raise ValueError("La ecuación del ejemplo no es exacta.")

    potencial = r["potencial"]

    return {
        "M": r["M"],
        "N": r["N"],
        "My": r["My"],
        "Nx": r["Nx"],
        "integral_M": r["integral_M"],
        "derivada_integral_M_y": r["derivada_integral_M_y"],
        "g_prima": r["g_prima"],
        "g_y": r["g_y"],
        "potencial": potencial,
        "potencial_expandido": sp.expand(potencial),
        "Fx": sp.simplify(sp.diff(potencial, x)),
        "Fy": sp.simplify(sp.diff(potencial, y)),
        "verificada": bool(r["potencial_verificado"]),
    }


def pasos_no_exacta(texto):
    """Calcula la comparación de derivadas de una ecuación no exacta."""
    r = resolver_no_exacta(texto)

    M, N = r["M"], r["N"]
    My, Nx = r["My"], r["Nx"]

    cociente_x = sp.simplify((My - Nx) / N) if N != 0 else None
    cociente_y = sp.simplify((Nx - My) / M) if M != 0 else None

    return {
        "M": M,
        "N": N,
        "My": My,
        "Nx": Nx,
        "diferencia": sp.simplify(My - Nx),
        "es_exacta": sp.simplify(My - Nx) == 0,
        "cociente_x": cociente_x,
        "cociente_x_solo_x": cociente_x is not None and not cociente_x.has(y),
        "cociente_y": cociente_y,
        "cociente_y_solo_y": cociente_y is not None and not cociente_y.has(x),
        "factor_integrante": r.get("factor_integrante"),
    }


def pasos_separable(texto, x0, y0):
    """Calcula todos los pasos de una ecuación de variables separables."""
    r = resolver_separable(texto, True, x0, y0)

    particular = r["solucion_particular"].rhs
    residuo = sp.simplify(
        sp.diff(particular, x) - r["expresion"].subs(y, particular)
    )

    return {
        "expresion": r["expresion"],
        "f_x": r["parte_x"],
        "g_y": r["parte_y"],
        "coeficiente": r["coeficiente"],
        "lado_y": r["lado_y"],
        "lado_x": r["lado_x"],
        "integral_y": r["integral_y"],
        "integral_x": r["integral_x"],
        "ecuacion_integrada": r["ecuacion_integrada"],
        "constantes": r["soluciones_constantes_verificadas"],
        "generales": r["soluciones_generales"],
        "condicion": r["condicion"],
        "particular": r["solucion_particular"],
        "residuo": residuo,
        "valor_inicial": sp.simplify(particular.subs(x, x0)),
        "verificada": bool(r["verificada"]) and residuo == 0,
        "x0": sp.nsimplify(x0),
        "y0": sp.nsimplify(y0),
    }


def tabla_de_valores(solucion, inicio, fin, cantidad=9):
    """Evalúa la solución con NumPy y devuelve una tabla."""
    valores_x, valores_y = evaluar_solucion(solucion, inicio, fin, cantidad)

    return pd.DataFrame({
        "x": valores_x,
        "y(x)": valores_y,
    })


# ============================================================
# INTERFAZ
# ============================================================

def _paso(numero, titulo):
    st.markdown(f"#### Paso {numero}. {titulo}")


def mostrar_ejemplo_lineal(
    texto,
    x0,
    y0,
    enunciado_latex,
    enfoque="lineal",
    intervalo=(-2, 4),
):
    """
    Ejemplo completo de una ecuación lineal resuelta con el
    factor integrante. enfoque='factor' detalla más el cálculo de μ.
    """
    try:
        d = _pasos_lineal_cache(texto, x0, y0, enfoque)
    except Exception as error:
        st.warning("No fue posible calcular el ejemplo resuelto.")
        st.caption(str(error))
        return

    _paso(1, "Enunciado")
    st.write("Resolver la ecuación con la condición inicial indicada:")
    st.latex(enunciado_latex)

    _paso(2, "Identificación de los elementos")
    st.write("Se compara con la forma estándar y' + P(x)y = Q(x):")
    st.latex(
        r"P(x)=" + sp.latex(d["P"]) + r",\qquad Q(x)=" + sp.latex(d["Q"])
    )

    _paso(3, "Fórmula que se utilizará")
    st.latex(
        r"\mu(x)=e^{\int P(x)\,dx},\qquad "
        r"y=\frac{1}{\mu(x)}\left(\int\mu(x)Q(x)\,dx+C\right)"
    )

    _paso(4, "Sustitución: cálculo del factor integrante")
    st.latex(
        r"\int P(x)\,dx=\int " + sp.latex(d["P"]) + r"\,dx="
        + sp.latex(d["integral_P"])
    )
    forma_exponencial = r"e^{" + sp.latex(d["integral_P"]) + "}"
    forma_simplificada = sp.latex(d["mu"])

    if forma_simplificada == forma_exponencial:
        st.latex(r"\mu(x)=" + forma_exponencial)
    else:
        st.latex(r"\mu(x)=" + forma_exponencial + "=" + forma_simplificada)

    if enfoque == "factor":
        st.caption(
            "Comprobación de la propiedad μ' = P(x)·μ: "
            f"μ' = {sp.simplify(sp.diff(d['mu'], x))} y "
            f"P·μ = {sp.simplify(d['P'] * d['mu'])}."
        )

    _paso(5, "Operaciones: multiplicar la ecuación por μ(x)")
    st.latex(
        sp.latex(d["mu"]) + r"\,y'+" + sp.latex(sp.simplify(d["mu"] * d["P"]))
        + r"\,y=" + sp.latex(d["mu_Q"])
    )
    st.write("El lado izquierdo es la derivada de un producto:")
    st.latex(
        r"\frac{d}{dx}\left(" + sp.latex(d["mu"]) + r"\,y\right)="
        + sp.latex(d["mu_Q"])
    )

    _paso(6, "Integración de ambos lados")
    st.latex(
        sp.latex(d["mu"]) + r"\,y=\int " + sp.latex(d["mu_Q"]) + r"\,dx="
        + sp.latex(d["integral_mu_Q"]) + "+C"
    )

    _paso(7, "Resultado")
    st.markdown("**Solución general** (despejando y):")
    st.latex(sp.latex(d["general"]))
    st.markdown(
        f"**Condición inicial** y({sp.latex(d['x0'])}) = {sp.latex(d['y0'])}:"
    )
    st.latex(r"C=" + sp.latex(d["constante"]))
    st.markdown("**Solución particular:**")
    st.latex(sp.latex(d["particular"]))

    _paso(8, "Interpretación")
    st.write(
        "La solución general describe una familia de curvas (una por cada C). "
        "La condición inicial selecciona la única curva que pasa por el punto "
        f"({d['x0']}, {d['y0']})."
    )

    _paso(9, "Verificación")
    st.latex(
        r"y'+P(x)\,y-Q(x)=" + sp.latex(d["residuo"])
    )
    st.latex(
        f"y({sp.latex(d['x0'])})=" + sp.latex(d["valor_inicial"])
    )

    if d["verificada"]:
        st.success(
            "La solución cumple la ecuación (el residuo es 0) y la "
            "condición inicial."
        )
    else:
        st.warning("La verificación simbólica no fue concluyente.")

    st.markdown("#### Tabla de valores y gráfica (calculadas con NumPy)")

    col_tabla, col_grafica = st.columns([1, 2])

    with col_tabla:
        try:
            st.dataframe(
                tabla_de_valores(d["particular"], *intervalo).round(4),
                hide_index=True,
                width="stretch",
            )
        except Exception as error:
            st.caption(f"No se pudo construir la tabla: {error}")

    with col_grafica:
        mostrar_png_metodo(
            png_solucion_metodo(
                d["particular"],
                inicio=intervalo[0],
                fin=intervalo[1],
                punto_inicial=(float(d["x0"]), float(d["y0"])),
            ),
            "Curva de la solución particular; el punto marca la "
            "condición inicial.",
        )


def mostrar_ejemplo_separable(texto, x0, y0, enunciado_latex, intervalo=(-2, 2)):
    """Ejemplo completo de variables separables en nueve pasos."""
    try:
        d = _pasos_separable_cache(texto, x0, y0)
    except Exception as error:
        st.warning("No fue posible calcular el ejemplo resuelto.")
        st.caption(str(error))
        return

    _paso(1, "Enunciado")
    st.latex(enunciado_latex)

    _paso(2, "Identificación de f(x) y g(y)")
    st.latex(
        r"\frac{dy}{dx}=" + sp.latex(d["expresion"])
        + r"\;\Rightarrow\; f(x)=" + sp.latex(d["coeficiente"] * d["f_x"])
        + r",\quad g(y)=" + sp.latex(d["g_y"])
    )

    _paso(3, "Fórmula que se utilizará")
    st.latex(r"\int\frac{dy}{g(y)}=\int f(x)\,dx+C")

    if d["constantes"]:
        st.write(
            "Antes de dividir entre g(y) se buscan sus raíces. "
            "Cada una es una solución constante:"
        )
        st.latex(
            r"g(y)=0\;\Rightarrow\;"
            + r",\;".join("y=" + sp.latex(c) for c in d["constantes"])
        )

    _paso(4, "Sustitución: separación de variables")
    st.latex(
        sp.latex(d["lado_y"]) + r"\,dy=" + sp.latex(d["lado_x"]) + r"\,dx"
    )

    _paso(5, "Operaciones: se plantean las integrales")
    st.latex(
        r"\int " + sp.latex(d["lado_y"]) + r"\,dy=\int "
        + sp.latex(d["lado_x"]) + r"\,dx"
    )

    _paso(6, "Integración y constante de integración")
    st.latex(sp.latex(d["ecuacion_integrada"]))

    if d["integral_y"].has(sp.Abs):
        st.caption(
            "Se escribe ln|y| porque la antiderivada de 1/y debe ser válida "
            "también cuando y es negativa."
        )

    _paso(7, "Resultado")
    st.markdown("**Solución general** (despejando y):")
    for rama in d["generales"]:
        st.latex(sp.latex(rama))

    if d["integral_y"].has(sp.Abs):
        st.caption(
            "Al despejar y de ln|y| aparece ±e^C; esa constante se renombra "
            "C₁ y puede ser positiva, negativa o cero."
        )

    st.markdown(
        f"**Condición inicial** y({sp.latex(d['x0'])}) = {sp.latex(d['y0'])}:"
    )
    st.latex(sp.latex(d["condicion"]["ecuacion_constante"]))
    st.latex(r"C=" + sp.latex(d["condicion"]["valor_c"]))
    st.markdown("**Solución particular:**")
    st.latex(sp.latex(d["particular"]))

    _paso(8, "Interpretación")
    st.write(
        "La solución general es una familia de curvas. La condición inicial "
        f"elige la que pasa por ({d['x0']}, {d['y0']})."
    )

    _paso(9, "Verificación por sustitución y derivación")
    st.latex(r"y'-f(x)\,g(y)=" + sp.latex(d["residuo"]))
    st.latex(f"y({sp.latex(d['x0'])})=" + sp.latex(d["valor_inicial"]))

    if d["verificada"]:
        st.success(
            "Al derivar la solución y sustituirla, la ecuación se cumple "
            "y también la condición inicial."
        )

    st.markdown("#### Tabla de valores y gráfica (calculadas con NumPy)")

    col_tabla, col_grafica = st.columns([1, 2])

    with col_tabla:
        try:
            st.dataframe(
                tabla_de_valores(d["particular"], *intervalo).round(4),
                hide_index=True,
                width="stretch",
            )
        except Exception as error:
            st.caption(f"No se pudo construir la tabla: {error}")

    with col_grafica:
        mostrar_png_metodo(
            png_solucion_metodo(
                d["particular"],
                inicio=intervalo[0],
                fin=intervalo[1],
                punto_inicial=(float(d["x0"]), float(d["y0"])),
            ),
            "Curva de la solución particular; el punto marca la "
            "condición inicial.",
        )


def mostrar_ejemplo_exacta(texto, enunciado_latex):
    """Ejemplo completo del método de ecuaciones exactas en siete pasos."""
    try:
        d = _pasos_exacta_cache(texto)
    except Exception as error:
        st.warning("No fue posible calcular el ejemplo resuelto.")
        st.caption(str(error))
        return

    st.write("Resolver la ecuación diferencial:")
    st.latex(enunciado_latex)

    _paso(1, "Identificar M y N")
    st.latex(
        r"M(x,y)=" + sp.latex(d["M"]) + r",\qquad N(x,y)=" + sp.latex(d["N"])
    )

    _paso(2, "Calcular M_y")
    st.latex(
        r"M_y=\frac{\partial}{\partial y}\left(" + sp.latex(d["M"])
        + r"\right)=" + sp.latex(d["My"])
    )

    _paso(3, "Calcular N_x")
    st.latex(
        r"N_x=\frac{\partial}{\partial x}\left(" + sp.latex(d["N"])
        + r"\right)=" + sp.latex(d["Nx"])
    )

    _paso(4, "Verificar la exactitud")
    st.latex(
        r"M_y=" + sp.latex(d["My"]) + r"=N_x"
    )
    st.success("Las derivadas parciales son iguales: la ecuación es exacta.")

    _paso(5, "Integrar M respecto de x")
    st.latex(
        r"F(x,y)=\int\left(" + sp.latex(d["M"]) + r"\right)dx+g(y)="
        + sp.latex(sp.expand(d["integral_M"])) + "+g(y)"
    )

    _paso(6, "Encontrar g'(y) y g(y)")
    st.write("Se deriva F respecto de y y se iguala a N:")
    st.latex(
        sp.latex(sp.expand(d["derivada_integral_M_y"])) + r"+g'(y)="
        + sp.latex(d["N"])
    )
    st.latex(r"g'(y)=" + sp.latex(d["g_prima"]))
    st.latex(
        r"g(y)=\int " + sp.latex(d["g_prima"]) + r"\,dy=" + sp.latex(d["g_y"])
    )

    _paso(7, "Construir la función potencial y la solución general")
    st.latex(r"F(x,y)=" + sp.latex(d["potencial_expandido"]))
    st.latex(r"\boxed{" + sp.latex(d["potencial_expandido"]) + r"=C}")

    st.markdown("**Verificación**")
    st.latex(
        r"F_x=" + sp.latex(sp.expand(d["Fx"])) + r"=M,\qquad F_y="
        + sp.latex(sp.expand(d["Fy"])) + r"=N"
    )

    if d["verificada"]:
        st.success("Las derivadas de F recuperan M y N.")

    st.markdown("**Interpretación**")
    st.write(
        "La solución no es una sola curva sino una familia: cada valor de C "
        "es una curva de nivel de la función potencial."
    )

    mostrar_png_metodo(
        png_curvas_nivel_metodo(
            d["potencial"],
            -4,
            4,
            -4,
            4,
            titulo="Curvas de nivel F(x,y) = C",
        ),
        "Cada curva corresponde a un valor distinto de la constante C.",
    )


def mostrar_ejemplo_no_exacta(texto, enunciado_latex):
    """Ejemplo de identificación de una ecuación no exacta."""
    try:
        d = _pasos_no_exacta_cache(texto)
    except Exception as error:
        st.warning("No fue posible calcular el ejemplo resuelto.")
        st.caption(str(error))
        return

    st.write("Analizar la ecuación diferencial:")
    st.latex(enunciado_latex)

    _paso(1, "Identificar M y N")
    st.latex(
        r"M(x,y)=" + sp.latex(d["M"]) + r",\qquad N(x,y)=" + sp.latex(d["N"])
    )

    _paso(2, "Calcular las derivadas parciales")
    st.latex(
        r"M_y=\frac{\partial}{\partial y}\left(" + sp.latex(d["M"])
        + r"\right)=" + sp.latex(d["My"])
    )
    st.latex(
        r"N_x=\frac{\partial}{\partial x}\left(" + sp.latex(d["N"])
        + r"\right)=" + sp.latex(d["Nx"])
    )

    _paso(3, "Comparar")
    st.latex(
        r"M_y-N_x=" + sp.latex(d["diferencia"])
        + (r"=0" if d["es_exacta"] else r"\neq 0")
    )

    if d["es_exacta"]:
        st.info("Las derivadas coinciden: la ecuación es exacta.")
        return

    st.error(
        "Las derivadas no coinciden: la ecuación NO es exacta y no tiene "
        "una función potencial directa."
    )

    _paso(4, "Interpretación y siguiente paso")
    st.write(
        "Para saber si un factor integrante sencillo puede volverla exacta, "
        "se calculan los dos cocientes:"
    )

    if d["cociente_x"] is not None:
        st.latex(
            r"\frac{M_y-N_x}{N}=" + sp.latex(d["cociente_x"])
        )
        st.caption(
            "Depende solo de x: existe μ(x)."
            if d["cociente_x_solo_x"]
            else "Depende también de y: no sirve para μ(x)."
        )

    if d["cociente_y"] is not None:
        st.latex(
            r"\frac{N_x-M_y}{M}=" + sp.latex(d["cociente_y"])
        )
        st.caption(
            "Depende solo de y: existe μ(y)."
            if d["cociente_y_solo_y"]
            else "Depende también de x: no sirve para μ(y)."
        )

    if d["factor_integrante"] is not None:
        st.success(
            "Se encontró un factor integrante: μ = "
            f"{sp.sstr(d['factor_integrante'])}. El procedimiento completo "
            "está en el módulo «Factor integrante en ecuaciones no exactas»."
        )


# ============================================================
# CACHÉ: los ejemplos fijos se calculan una sola vez
# ============================================================

_pasos_lineal_cache = st.cache_data(show_spinner=False, max_entries=64)(pasos_lineal)
_pasos_separable_cache = st.cache_data(show_spinner=False, max_entries=64)(pasos_separable)
_pasos_exacta_cache = st.cache_data(show_spinner=False, max_entries=64)(pasos_exacta)
_pasos_no_exacta_cache = st.cache_data(show_spinner=False, max_entries=64)(pasos_no_exacta)
