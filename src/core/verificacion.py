"""
Verificación del tipo de ecuación para cada módulo.

Cuando el estudiante escribe una ecuación en la pizarra de un método,
esta función responde si la ecuación corresponde o no a ese método y,
si no corresponde, qué módulo de VanessaEDO conviene usar.

Solo analiza la entrada (lee la ecuación y comprueba su forma con
SymPy); no resuelve nada. La resolución es propia de cada módulo.
"""

import re

import sympy as sp

from src.core.parser import (
    _resolver_derivada_despues_de_igualdad,
    clasificar_ecuacion,
    es_separable,
    normalizar_texto,
    x,
    y,
)


NOMBRES_MODULOS = {
    "separables": "1. Variables separables",
    "lineales": "2. Ecuaciones lineales",
    "factor": "3. Factor integrante",
    "exactas": "4. Ecuaciones exactas",
    "no_exactas": "5. Ecuaciones no exactas",
    "factor_no_exactas": "6. Factor integrante (no exactas)",
}

# Tipo devuelto por el clasificador → módulo sugerido.
SUGERENCIAS = {
    "Variables separables": "1. Variables separables",
    "Ecuacion lineal": "2. Ecuaciones lineales o 3. Factor integrante",
    "Ecuacion exacta": "4. Ecuaciones exactas",
    "Ecuacion no exacta": "5. Ecuaciones no exactas",
    "Factor integrante en ecuaciones no exactas":
        "5. Ecuaciones no exactas o 6. Factor integrante (no exactas)",
}


def _es_forma_diferencial(texto):
    compacto = texto.replace(" ", "").lower()
    return (
        bool(re.search(r"d[xy]", compacto))
        and "dy/dx" not in compacto
        and "y'" not in compacto
    )


def _derivadas_parciales(texto):
    from src.core.parser import DX, DY  # noqa: F401  (símbolos internos)
    from src.core.forma_diferencial import extraer_mn

    M, N = extraer_mn(texto)
    return M, N, sp.simplify(sp.diff(M, y)), sp.simplify(sp.diff(N, x))


def _es_lineal(f):
    """f(x, y) es lineal en y si f = −P(x)·y + Q(x)."""
    f = sp.expand(f)
    return sp.simplify(sp.diff(f, y, 2)) == 0 and not sp.diff(f, y).has(y)


def verificar_para_modulo(texto, modulo):
    """
    Devuelve (corresponde, mensaje):
        corresponde = True  → la ecuación sí es del método;
        corresponde = False → no lo es (el mensaje explica por qué y sugiere);
        corresponde = None  → todavía no se puede leer la ecuación.
    """
    texto = normalizar_texto(texto or "")
    if not texto.strip():
        return None, "Escribe una ecuación para comprobar si corresponde a este método."

    nombre = NOMBRES_MODULOS[modulo]

    try:
        if modulo in ("separables", "lineales", "factor"):
            if _es_forma_diferencial(texto):
                if modulo == "separables":
                    # M dx + N dy = 0  ⇔  dy/dx = −M/N. Es separable si
                    # −M/N se puede escribir como f(x)·g(y); así se
                    # reconocen M(x)dx + N(y)dy = 0 (que el clasificador
                    # general etiqueta como exacta) y casos como y dx − x dy = 0.
                    M, N, _, _ = _derivadas_parciales(texto)
                    if N != 0 and es_separable(sp.simplify(-M / N)):
                        if not M.has(y) and not N.has(x):
                            return True, (
                                "Sí es una ecuación de variables separables: "
                                "tiene la forma M(x) dx + N(y) dy = 0, cada "
                                "diferencial está acompañado solo por su variable."
                            )
                        return True, (
                            "Sí es una ecuación de variables separables: "
                            "dy/dx = −M/N se puede escribir como f(x)·g(y)."
                        )
                    return False, _no_corresponde(nombre, texto)
                return False, (
                    "No es una ecuación lineal escrita con y' o dy/dx: está en la "
                    "forma M dx + N dy = 0. " + _sugerencia(texto)
                )

            f = _resolver_derivada_despues_de_igualdad(texto)

            if modulo == "separables":
                if es_separable(f):
                    return True, (
                        "Sí es una ecuación de variables separables: dy/dx se "
                        "puede escribir como f(x)·g(y)."
                    )
                return False, (
                    "No es de variables separables: dy/dx no se puede factorizar "
                    "como f(x)·g(y). " + _sugerencia(texto)
                )

            if _es_lineal(f):
                return True, (
                    "Sí es una ecuación lineal de primer orden: y y y' aparecen "
                    "con exponente 1, de la forma y' + P(x)y = Q(x)."
                )
            return False, (
                "No es lineal: y aparece con exponente distinto de 1, dentro de "
                "una función o multiplicada por sí misma. " + _sugerencia(texto)
            )

        # Métodos con la forma M(x,y)dx + N(x,y)dy = 0
        if not _es_forma_diferencial(texto):
            return False, (
                "Este método usa la forma M(x,y)dx + N(x,y)dy = 0, con dx y dy. "
                + _sugerencia(texto)
            )

        M, N, My, Nx = _derivadas_parciales(texto)
        exacta = sp.simplify(My - Nx) == 0

        if modulo == "exactas":
            if exacta:
                return True, f"Sí es exacta: ∂M/∂y = ∂N/∂x = {sp.sstr(My)}."
            return False, (
                f"No es exacta: ∂M/∂y = {sp.sstr(My)} y ∂N/∂x = {sp.sstr(Nx)} "
                "son diferentes. Usa 5. Ecuaciones no exactas."
            )

        if exacta:
            return False, (
                "No es una ecuación no exacta: ∂M/∂y = ∂N/∂x, así que ya es "
                "exacta. Usa 4. Ecuaciones exactas."
            )

        if modulo == "no_exactas":
            return True, (
                f"Sí es no exacta: ∂M/∂y = {sp.sstr(My)} y ∂N/∂x = {sp.sstr(Nx)} "
                "son diferentes."
            )

        # factor_no_exactas: debe existir μ(x) o μ(y)
        cociente_x = sp.simplify((My - Nx) / N) if N != 0 else None
        cociente_y = sp.simplify((Nx - My) / M) if M != 0 else None
        if cociente_x is not None and not cociente_x.has(y):
            return True, (
                "Sí corresponde: es no exacta y (M_y − N_x)/N = "
                f"{sp.sstr(cociente_x)} depende solo de x, así que existe μ(x)."
            )
        if cociente_y is not None and not cociente_y.has(x):
            return True, (
                "Sí corresponde: es no exacta y (N_x − M_y)/M = "
                f"{sp.sstr(cociente_y)} depende solo de y, así que existe μ(y)."
            )
        return False, (
            "Es no exacta, pero ningún cociente depende de una sola variable: "
            "no existe un factor integrante μ(x) ni μ(y) sencillo."
        )

    except Exception as error:
        return None, f"Todavía no se puede analizar la ecuación: {error}"


def _sugerencia(texto):
    tipo = clasificar_ecuacion(texto)["tipo"]
    if tipo in SUGERENCIAS:
        return f"Parece ser de otro tipo: prueba con el módulo {SUGERENCIAS[tipo]}."
    return "No se identificó un método del programa que la resuelva."


def _no_corresponde(nombre, texto):
    return f"No corresponde al método {nombre}. " + _sugerencia(texto)
