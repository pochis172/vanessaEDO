"""
Supuestos sobre las constantes simbólicas y verificación numérica.

Cuando el estudiante escribe una constante con letra (por ejemplo
y' + k*y = x), SymPy separa el caso k = 0 del caso k ≠ 0 y devuelve una
solución por casos (Piecewise) con la que no se puede despejar una
constante C única. Como en el curso, se supone que cada constante es
un número real distinto de cero; la interfaz muestra ese supuesto.
"""

import sympy as sp

from src.core.parser import x, y


def constantes_no_nulas(expresion, excluir=()):
    """
    Reemplaza cada constante simbólica de la expresión (todas las letras
    menos x, y y las de excluir) por un símbolo real y distinto de cero
    con el mismo nombre.

    Devuelve (expresion_nueva, lista_de_supuestos).
    """
    excluidos = {x, y, *excluir}
    reemplazos = {}

    for simbolo in sorted(expresion.free_symbols, key=lambda s: s.name):
        if simbolo in excluidos or not isinstance(simbolo, sp.Symbol):
            continue
        reemplazos[simbolo] = sp.Symbol(
            simbolo.name,
            real=True,
            nonzero=True,
        )

    if not reemplazos:
        return expresion, []

    supuestos = [
        f"Se supone que {nombre} es una constante real distinta de cero."
        for nombre in sorted(s.name for s in reemplazos)
    ]

    return expresion.xreplace(reemplazos), supuestos


def residuo_es_cero_numericamente(residuo, constantes=()):
    """
    Comprueba numéricamente que residuo(x) = 0 en puntos de los dos
    lados de cada tramo (−6 ≤ x ≤ 6). Sirve para soluciones por tramos
    (|x|) que sp.simplify no logra reducir a cero.

    Las constantes que queden (C1, k...) se sustituyen por valores de
    prueba distintos de cero.
    """
    valores = {}

    for indice, simbolo in enumerate(
        sorted(residuo.free_symbols - {x}, key=lambda s: s.name)
    ):
        valores[simbolo] = sp.Rational(3 + indice, 2)

    residuo = residuo.subs(valores)

    if residuo.free_symbols - {x}:
        return False

    comprobados = 0

    for k in range(-42, 43):
        punto = sp.Rational(k, 7) + sp.Rational(1, 97)

        try:
            valor = complex(sp.N(residuo.subs(x, punto), 30))
        except (TypeError, ValueError, ZeroDivisionError):
            continue

        if valor != valor or abs(valor) == float("inf"):
            continue

        if abs(valor) > 1e-9:
            return False

        comprobados += 1

    return comprobados >= 20
