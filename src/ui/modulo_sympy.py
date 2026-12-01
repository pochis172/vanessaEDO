"""
Módulo SymPy: qué es, cómo se usa en VanessaEDO y una calculadora
simbólica interactiva.

La lógica (leer_expresion, operar) no usa Streamlit y se prueba
por separado.
"""

import sympy as sp
import streamlit as st

from src.ui.reglas_sympy import pasos_derivada, pasos_integral
from src.core.parser import (
    _parsear_expresion_segura,
    normalizar_texto,
    x,
    y,
)
from src.ui.laboratorio_sympy_avanzado import render_laboratorio_edo_sympy


OPERACIONES = (
    "Derivar",
    "Integrar",
    "Simplificar",
    "Expandir",
    "Factorizar",
    "Resolver (expresión = 0)",
    "Sustituir un valor",
    "Resolver ecuación diferencial y' = f(x, y)",
)

VARIABLES = {"x": x, "y": y}

# Ejemplos de la pizarra: nombre → (expresión, operación, valor)
EJEMPLOS_CALCULADORA = {
    "Derivar un producto: x²·sin(x)": ("x^2*sin(x)", "Derivar", None),
    "Derivar una exponencial: e^(3x)·x": ("exp(3*x)*x", "Derivar", None),
    "Integrar un polinomio: 3x² + 2x − 5": ("3*x^2 + 2*x - 5", "Integrar", None),
    "Integrar un producto: x·e^(2x)": ("x*exp(2*x)", "Integrar", None),
    "Simplificar una identidad: sin²x + cos²x": ("sin(x)^2 + cos(x)^2", "Simplificar", None),
    "Simplificar una fracción: (x² − 1)/(x − 1)": ("(x^2 - 1)/(x - 1)", "Simplificar", None),
    "Expandir un binomio: (x + 1)³": ("(x + 1)^3", "Expandir", None),
    "Factorizar: x² − 5x + 6": ("x^2 - 5*x + 6", "Factorizar", None),
    "Resolver: x² − 5x + 6 = 0": ("x^2 - 5*x + 6", "Resolver (expresión = 0)", None),
    "Sustituir x = 2 en x³ − 4x": ("x^3 - 4*x", "Sustituir un valor", "2"),
    "Ecuación diferencial: y' = x·y": ("x*y", "Resolver ecuación diferencial y' = f(x, y)", None),
    "Ecuación diferencial: y' = −2y + x": ("-2*y + x", "Resolver ecuación diferencial y' = f(x, y)", None),
}


# ============================================================
# LÓGICA
# ============================================================

def leer_expresion(texto):
    """Convierte el texto en una expresión de SymPy sin simplificarla."""
    texto = normalizar_texto(str(texto or ""))

    if not texto.strip():
        raise ValueError("Escribe una expresión matemática.")

    if "=" in texto:
        raise ValueError(
            "Escribe solo una expresión, sin signo '='. Para resolver "
            "una ecuación f(x) = g(x), escribe f(x) - g(x) y elige "
            "«Resolver»."
        )

    return _parsear_expresion_segura(texto, None)


def _terminos(expresion):
    """Términos de una suma (o la expresión completa si no es suma)."""
    return list(sp.Add.make_args(sp.expand(expresion, mul=False, multinomial=False)))


def operar(texto, operacion, nombre_variable="x", valor=None):
    """
    Aplica una operación simbólica y devuelve la entrada, el resultado,
    la notación, el código equivalente, una comprobación y la lista de
    pasos. Cada paso es el resultado de una operación real de SymPy.
    """
    if operacion not in OPERACIONES:
        raise ValueError(f"Operación no reconocida: {operacion}")

    variable = VARIABLES[nombre_variable]
    expresion = leer_expresion(texto)
    v = nombre_variable
    L = sp.latex

    comprobacion = None
    pasos = []

    if operacion == "Derivar":
        notacion = rf"\frac{{d}}{{d{v}}}\left({L(expresion)}\right)"
        codigo = f"sp.diff(expr, {v})"
        reglas = pasos_derivada(expresion, variable)
        if reglas:
            pasos.append((
                "Reglas de derivación aplicadas (identificadas en la estructura "
                "de la expresión; cada derivada la calcula sp.diff):",
                notacion,
            ))
            pasos.extend(reglas)

        resultado = sp.diff(expresion, variable)
        simplificado = sp.simplify(resultado)
        pasos.append(("Resultado (sp.diff):", L(resultado)))
        if simplificado != resultado:
            pasos.append(("Forma equivalente simplificada (sp.simplify):", L(simplificado)))

    elif operacion == "Integrar":
        notacion = rf"\int {L(expresion)}\,d{v}"
        codigo = f"sp.integrate(expr, {v})"
        reglas = pasos_integral(expresion, variable)
        if reglas:
            pasos.append((
                "Reglas de integración que aplicó SymPy (integral_steps), en "
                "orden:",
                notacion,
            ))
            pasos.extend(reglas)
        else:
            pasos.append((
                "SymPy resolvió esta integral con sus algoritmos generales "
                "(no con una regla de tabla), así que no hay una secuencia "
                "única de reglas que mostrar.",
                notacion,
            ))

        resultado = sp.integrate(expresion, variable)

        if resultado.has(sp.Integral):
            raise ValueError(
                "SymPy no encontró una antiderivada en funciones elementales."
            )

        pasos.append(("Resultado (sp.integrate), más la constante C:", L(resultado) + "+C"))
        derivada = sp.simplify(sp.diff(resultado, variable))
        comprobacion = sp.simplify(derivada - expresion) == 0
        pasos.append((
            "Comprobación: al derivar el resultado se recupera la función original.",
            rf"\frac{{d}}{{d{v}}}\left({L(resultado)}\right)={L(derivada)}",
        ))

    elif operacion == "Simplificar":
        notacion = L(expresion)
        codigo = "sp.simplify(expr)"
        racional = sp.cancel(sp.together(expresion))
        if racional != expresion:
            pasos.append(("Se reúne en una sola fracción y se cancelan factores comunes (sp.together, sp.cancel):", L(racional)))
        trigo = sp.trigsimp(racional)
        if trigo != racional:
            pasos.append(("Se aplican identidades trigonométricas (sp.trigsimp):", L(trigo)))
        resultado = sp.simplify(expresion)
        pasos.append(("Forma más simple encontrada (sp.simplify):", L(resultado)))
        comprobacion = sp.simplify(resultado - expresion) == 0

    elif operacion == "Expandir":
        notacion = L(expresion)
        codigo = "sp.expand(expr)"
        resultado = sp.expand(expresion)
        pasos.append(("Se multiplican todos los factores y se agrupan los términos semejantes (sp.expand):", L(resultado)))
        comprobacion = sp.simplify(resultado - expresion) == 0

    elif operacion == "Factorizar":
        notacion = L(expresion)
        codigo = "sp.factor(expr)"
        expandida = sp.expand(expresion)
        pasos.append(("Forma desarrollada del polinomio (sp.expand):", L(expandida)))
        if expandida.is_polynomial(variable):
            raices = sp.roots(sp.Poly(expandida, variable))
            if raices:
                pasos.append((
                    "Raíces del polinomio (sp.roots), cada una da un factor (x − r):",
                    r",\;".join(rf"{v}={L(r)}" for r in raices),
                ))
        resultado = sp.factor(expresion)
        pasos.append(("Producto de factores (sp.factor):", L(resultado)))
        comprobacion = sp.simplify(sp.expand(resultado) - expandida) == 0

    elif operacion == "Resolver (expresión = 0)":
        notacion = L(expresion) + "=0"
        codigo = f"sp.solve(sp.Eq(expr, 0), {v})"
        factorizada = sp.factor(expresion)
        if factorizada != expresion:
            pasos.append(("Se factoriza la expresión (sp.factor):", L(factorizada) + "=0"))
        resultado = sp.solve(sp.Eq(expresion, 0), variable)
        pasos.append((
            "Valores que anulan la expresión (sp.solve):",
            r",\;".join(rf"{v}={L(r)}" for r in resultado) or r"\text{sin soluciones}",
        ))
        for raiz in resultado:
            pasos.append((
                f"Comprobación sustituyendo {v} = {sp.sstr(raiz)}:",
                rf"{L(expresion.subs(variable, raiz))}={L(sp.simplify(expresion.subs(variable, raiz)))}",
            ))
        comprobacion = all(
            sp.simplify(expresion.subs(variable, raiz)) == 0 for raiz in resultado
        )

    elif operacion == "Sustituir un valor":
        if valor is None or str(valor).strip() == "":
            raise ValueError("Escribe el valor que quieres sustituir.")
        numero = leer_expresion(valor)
        notacion = L(expresion) + rf"\Big|_{{{v}={L(numero)}}}"
        codigo = f"expr.subs({v}, {sp.sstr(numero)})"
        sustituida = expresion.subs(variable, sp.UnevaluatedExpr(numero))
        pasos.append((f"Se reemplaza {v} por {sp.sstr(numero)} (subs):", L(sustituida)))
        resultado = sp.simplify(expresion.subs(variable, numero))
        pasos.append(("Se simplifica (valor exacto):", L(resultado)))
        if resultado.is_number:
            pasos.append(("Valor decimal (sp.N):", L(sp.N(resultado, 10))))

    else:  # Ecuación diferencial
        Y = sp.Function("y")
        derecha = expresion.subs(y, Y(x))
        ecuacion = sp.Eq(Y(x).diff(x), derecha)
        notacion = L(ecuacion)
        codigo = "sp.dsolve(sp.Eq(y(x).diff(x), f), y(x))"
        pasos.append(("Se escribe la ecuación con y como función de x:", L(ecuacion)))
        try:
            clasificacion = sp.classify_ode(ecuacion, Y(x))
        except Exception:
            clasificacion = ()
        nombres = {
            "separable": "variables separables",
            "1st_linear": "lineal de primer orden",
            "1st_exact": "exacta",
            "Bernoulli": "de Bernoulli",
            "1st_homogeneous_coeff_best": "homogénea",
        }
        tipos = [nombre for clave, nombre in nombres.items() if clave in clasificacion]
        if tipos:
            pasos.append((
                "SymPy identifica el tipo de ecuación (sp.classify_ode): "
                + ", ".join(tipos) + ".",
                r"\text{" + tipos[0] + "}",
            ))
        solucion = sp.dsolve(ecuacion, Y(x))
        soluciones = solucion if isinstance(solucion, list) else [solucion]
        pasos.append((
            "Solución general (sp.dsolve):",
            r",\quad ".join(L(s) for s in soluciones),
        ))
        verificaciones = [sp.checkodesol(ecuacion, s)[0] for s in soluciones]
        comprobacion = all(verificaciones)
        pasos.append((
            "Verificación (sp.checkodesol): se sustituye en la ecuación y el residuo es 0.",
            r"\text{" + ("correcta" if comprobacion else "no concluyente") + "}",
        ))
        resultado = soluciones[0] if len(soluciones) == 1 else soluciones

    return {
        "expresion": expresion,
        "operacion": operacion,
        "variable": variable,
        "resultado": resultado,
        "notacion": notacion,
        "codigo": codigo,
        "comprobacion": comprobacion,
        "pasos": pasos,
        "valor": valor,
    }


def tabla_y_grafica(datos, inicio=-4, fin=4, puntos=9):
    """
    Para operaciones de una variable que producen otra función de x
    (derivar, integrar, simplificar, expandir, factorizar), evalúa la
    expresión original y el resultado con NumPy.
    """
    import numpy as np

    if datos["operacion"] not in (
        "Derivar", "Integrar", "Simplificar", "Expandir", "Factorizar",
    ):
        return None

    original, resultado = datos["expresion"], datos["resultado"]

    if not isinstance(resultado, sp.Basic):
        return None
    if (original.free_symbols | resultado.free_symbols) - {x}:
        return None

    f = sp.lambdify(x, original, "numpy")
    g = sp.lambdify(x, resultado, "numpy")
    xs = np.linspace(inicio, fin, puntos)
    xs_graf = np.linspace(inicio, fin, 200)

    with np.errstate(all="ignore"):
        tabla = {
            "x": xs,
            "Expresión original": np.asarray(f(xs), dtype=float) * np.ones_like(xs),
            "Resultado": np.asarray(g(xs), dtype=float) * np.ones_like(xs),
        }
        grafica = {
            "x": xs_graf,
            "Expresión original": np.asarray(f(xs_graf), dtype=float) * np.ones_like(xs_graf),
            "Resultado": np.asarray(g(xs_graf), dtype=float) * np.ones_like(xs_graf),
        }

    return tabla, grafica


def ejemplos_guiados():
    """Ejemplos de la sección de aprendizaje, calculados en vivo."""
    f = sp.Function("y")

    expresion = x**2 * sp.sin(x)
    edo = sp.Eq(f(x).diff(x), x * f(x))
    solucion_edo = sp.dsolve(edo, f(x), ics={f(0): 1})

    return [
        {
            "titulo": "Declarar símbolos y construir expresiones",
            "explicacion": "Un símbolo es una variable matemática sin valor "
                           "numérico. Con símbolos se construyen expresiones "
                           "exactas.",
            "codigo": "x = sp.Symbol('x')\nexpr = x**2 * sp.sin(x)",
            "resultado": sp.latex(expresion),
        },
        {
            "titulo": "Derivar",
            "explicacion": "sp.diff aplica las reglas de derivación "
                           "(aquí, la regla del producto).",
            "codigo": "sp.diff(x**2 * sp.sin(x), x)",
            "resultado": sp.latex(sp.diff(expresion, x)),
        },
        {
            "titulo": "Integrar",
            "explicacion": "sp.integrate devuelve una antiderivada exacta "
                           "(sin la constante C).",
            "codigo": "sp.integrate(x * sp.exp(2*x), x)",
            "resultado": sp.latex(sp.integrate(x * sp.exp(2 * x), x)),
        },
        {
            "titulo": "Simplificar",
            "explicacion": "sp.simplify busca una forma equivalente más corta.",
            "codigo": "sp.simplify(sp.sin(x)**2 + sp.cos(x)**2)",
            "resultado": sp.latex(sp.simplify(sp.sin(x)**2 + sp.cos(x)**2)),
        },
        {
            "titulo": "Resolver ecuaciones algebraicas",
            "explicacion": "sp.solve encuentra los valores que anulan "
                           "la expresión.",
            "codigo": "sp.solve(x**2 - 5*x + 6, x)",
            "resultado": sp.latex(sp.solve(x**2 - 5 * x + 6, x)),
        },
        {
            "titulo": "Derivadas parciales",
            "explicacion": "Se usan en ecuaciones exactas para comprobar "
                           "M_y = N_x.",
            "codigo": "sp.diff(2*x + y, y), sp.diff(x + 2*y, x)",
            "resultado": sp.latex((sp.diff(2 * x + y, y), sp.diff(x + 2 * y, x))),
        },
        {
            "titulo": "Resolver ecuaciones diferenciales",
            "explicacion": "sp.dsolve resuelve la EDO; ics aplica la "
                           "condición inicial.",
            "codigo": "y = sp.Function('y')\n"
                      "sp.dsolve(sp.Eq(y(x).diff(x), x*y(x)), y(x), "
                      "ics={y(0): 1})",
            "resultado": sp.latex(solucion_edo),
        },
        {
            "titulo": "Verificar una solución",
            "explicacion": "sp.checkodesol sustituye la solución en la "
                           "ecuación y comprueba que el residuo sea 0.",
            "codigo": "sp.checkodesol(edo, solucion)",
            "resultado": sp.latex(sp.checkodesol(edo, solucion_edo)),
        },
    ]


def aplicaciones_reales():
    """Problemas reales resueltos con SymPy (resultados calculados en vivo)."""
    t, q = sp.symbols("t q", real=True)

    posicion = 5 * t**2 + 2 * t
    ganancia = -2 * q**2 + 40 * q - 50
    q_optimo = sp.solve(sp.diff(ganancia, q), q)[0]
    C = sp.Function("C")
    concentracion = sp.dsolve(
        sp.Eq(C(t).diff(t), -sp.Rational(1, 5) * C(t)), C(t), ics={C(0): 100}
    )
    vida_media = sp.solve(sp.Eq(concentracion.rhs, 50), t)[0]

    return [
        {
            "area": "Física",
            "problema": "Un objeto se mueve con posición s(t) = 5t² + 2t. "
                        "¿Cuál es su velocidad?",
            "codigo": "sp.diff(5*t**2 + 2*t, t)",
            "resultado": r"v(t)=" + sp.latex(sp.diff(posicion, t)),
            "explicacion": "La velocidad es la derivada de la posición.",
        },
        {
            "area": "Ingeniería",
            "problema": "¿Qué área hay bajo la curva y = 3x² entre x = 0 y "
                        "x = 2? (por ejemplo, el trabajo de una fuerza)",
            "codigo": "sp.integrate(3*x**2, (x, 0, 2))",
            "resultado": sp.latex(sp.integrate(3 * x**2, (x, 0, 2))),
            "explicacion": "Una integral definida da el valor exacto.",
        },
        {
            "area": "Economía",
            "problema": "La ganancia de una empresa es G(q) = −2q² + 40q − 50. "
                        "¿Cuántas unidades conviene producir?",
            "codigo": "sp.solve(sp.diff(G, q), q)",
            "resultado": r"q=" + sp.latex(q_optimo) + r",\quad G="
                         + sp.latex(ganancia.subs(q, q_optimo)),
            "explicacion": "El máximo está donde la derivada vale cero.",
        },
        {
            "area": "Medicina",
            "problema": "Un medicamento se elimina según dC/dt = −C/5 con "
                        "C(0) = 100 mg. ¿Cuándo queda la mitad?",
            "codigo": "sp.dsolve(sp.Eq(C(t).diff(t), -C(t)/5), C(t), "
                      "ics={C(0): 100})",
            "resultado": sp.latex(concentracion) + r",\quad t_{1/2}="
                         + sp.latex(vida_media) + r"\approx"
                         + f"{float(vida_media):.2f}",
            "explicacion": "Es una ecuación diferencial de variables "
                           "separables: SymPy da la fórmula y la vida media "
                           "exacta.",
        },
    ]


def ejemplo_paso_a_paso_sympy():
    """Resuelve y' = x·y, y(0) = 1 completamente con SymPy, paso a paso."""
    Y = sp.Function("y")
    ecuacion = sp.Eq(Y(x).diff(x), x * Y(x))
    general = sp.dsolve(ecuacion, Y(x))
    particular = sp.dsolve(ecuacion, Y(x), ics={Y(0): 1})
    valor_exacto = particular.rhs.subs(x, 1)

    return [
        ("Declarar los símbolos", "x = sp.Symbol('x')\ny = sp.Function('y')",
         r"x,\; y(x)"),
        ("Escribir la ecuación", "edo = sp.Eq(y(x).diff(x), x*y(x))",
         sp.latex(ecuacion)),
        ("Separar e integrar cada lado",
         "sp.integrate(1/y, y), sp.integrate(x, x)",
         sp.latex(sp.integrate(1 / y, y)) + "=" + sp.latex(sp.integrate(x, x))
         + "+C"),
        ("Obtener la solución general", "sp.dsolve(edo, y(x))",
         sp.latex(general)),
        ("Aplicar la condición inicial y(0) = 1",
         "sp.dsolve(edo, y(x), ics={y(0): 1})", sp.latex(particular)),
        ("Verificar la solución", "sp.checkodesol(edo, solucion)",
         sp.latex(sp.checkodesol(ecuacion, particular))),
        ("Evaluar en x = 1 (exacto y decimal)", "sol.subs(x, 1), sp.N(...)",
         sp.latex(valor_exacto) + r"\approx" + f"{float(valor_exacto):.6f}"),
    ]


def comparacion_sympy_numpy():
    """Resuelve los mismos problemas de forma exacta y numérica."""
    import numpy as np

    xs = np.linspace(0, 1, 11)
    integral_numerica = float(np.trapezoid(xs**2, xs))
    h = 1e-3
    derivada_numerica = float((np.sin(h) - np.sin(-h)) / (2 * h))
    raices = np.roots([1, 0, -2])

    filas = [
        ("Raíz cuadrada de 2", sp.sqrt(2), float(np.sqrt(2))),
        ("Integral de x² entre 0 y 1", sp.integrate(x**2, (x, 0, 1)),
         integral_numerica),
        ("Derivada de sin(x) en x = 0", sp.diff(sp.sin(x), x).subs(x, 0),
         derivada_numerica),
        ("Raíz positiva de x² − 2 = 0", max(sp.solve(x**2 - 2, x)),
         float(max(raices.real))),
    ]

    return [
        {
            "problema": nombre,
            "sympy": sp.latex(exacto),
            "sympy_texto": sp.sstr(exacto),
            "numpy": numerico,
            "error": abs(float(exacto) - numerico),
        }
        for nombre, exacto, numerico in filas
    ]


def sympy_en_cada_modulo():
    """
    Muestra, módulo por módulo, la operación de SymPy que realiza
    VanessaEDO y su resultado calculado en este momento.
    """
    Y = sp.Function("y")
    C1 = sp.Symbol("C1")
    P_, D_ = sp.symbols("P D", nonnegative=True)
    a, b, d, g = sp.symbols("alpha beta delta gamma", positive=True)

    edo_separable = sp.Eq(Y(x).diff(x), x * Y(x))
    general_separable = sp.dsolve(edo_separable, Y(x))

    M_exacta, N_exacta = 2 * x + y, x + 2 * y
    M_no, N_no = y, 2 * x
    cociente = sp.simplify((sp.diff(M_no, y) - sp.diff(N_no, x)) / N_no)

    return [
        {
            "modulo": "Variables separables",
            "funciones": "integrate, dsolve",
            "para_que": "Integrar cada lado después de separar y obtener la "
                        "solución general. SymPy devuelve log(y); el programa "
                        "lo muestra como ln|y| para que valga también si y < 0.",
            "codigo": "sp.integrate(1/y, y)\n"
                      "sp.dsolve(sp.Eq(y(x).diff(x), x*y(x)), y(x))",
            "resultado": sp.latex(sp.integrate(1 / y, y)) + r",\qquad "
                         + sp.latex(general_separable),
        },
        {
            "modulo": "Condición inicial",
            "funciones": "solve, subs",
            "para_que": "Despejar la constante C a partir de y(x₀) = y₀.",
            "codigo": "sp.solve(sp.Eq(C1*sp.exp(0**2/2), 1), C1)",
            "resultado": "C_1=" + sp.latex(
                sp.solve(sp.Eq(C1 * sp.exp(sp.Integer(0) ** 2 / 2), 1), C1)[0]
            ),
        },
        {
            "modulo": "Lineales y factor integrante",
            "funciones": "integrate, exp, simplify",
            "para_que": "Calcular μ(x) = e^(∫P dx) e integrar μ·Q.",
            "codigo": "mu = sp.exp(sp.integrate(2, x))\n"
                      "sp.integrate(mu*x, x)",
            "resultado": r"\mu=" + sp.latex(sp.exp(sp.integrate(2, x)))
                         + r",\qquad \int\mu Q\,dx="
                         + sp.latex(sp.simplify(
                             sp.integrate(sp.exp(2 * x) * x, x))),
        },
        {
            "modulo": "Ecuaciones exactas",
            "funciones": "diff (derivadas parciales), integrate",
            "para_que": "Comprobar M_y = N_x y construir la función potencial.",
            "codigo": "sp.diff(2*x + y, y), sp.diff(x + 2*y, x)\n"
                      "sp.integrate(2*x + y, x)",
            "resultado": r"M_y=" + sp.latex(sp.diff(M_exacta, y))
                         + r",\;N_x=" + sp.latex(sp.diff(N_exacta, x))
                         + r",\;\int M\,dx=" + sp.latex(
                             sp.integrate(M_exacta, x)),
        },
        {
            "modulo": "Ecuaciones no exactas",
            "funciones": "diff, simplify",
            "para_que": "Detectar que M_y ≠ N_x.",
            "codigo": "sp.simplify(sp.diff(y, y) - sp.diff(2*x, x))",
            "resultado": r"M_y-N_x=" + sp.latex(
                sp.simplify(sp.diff(M_no, y) - sp.diff(N_no, x))),
        },
        {
            "modulo": "Factor integrante en no exactas",
            "funciones": "simplify, free_symbols, integrate, exp",
            "para_que": "Saber si el cociente depende de una sola variable "
                        "y calcular μ.",
            "codigo": "q = sp.simplify((My - Nx)/N)\n"
                      "q.free_symbols, sp.exp(sp.integrate(q, x))",
            "resultado": r"\frac{M_y-N_x}{N}=" + sp.latex(cociente)
                         + r",\qquad \mu(x)=" + sp.latex(
                             sp.simplify(sp.exp(sp.integrate(cociente, x)))),
        },
        {
            "modulo": "Modelo Lotka-Volterra",
            "funciones": "solve (sistema de ecuaciones)",
            "para_que": "Calcular los equilibrios de forma exacta, para "
                        "cualquier valor de los parámetros.",
            "codigo": "sp.solve([a*P - b*P*D, d*P*D - g*D], [P, D])",
            "resultado": sp.latex(
                sp.solve([a * P_ - b * P_ * D_, d * P_ * D_ - g * D_], [P_, D_])
            ),
        },
        {
            "modulo": "Verificación (todos los métodos)",
            "funciones": "diff, subs, simplify, checkodesol",
            "para_que": "Sustituir la solución en la ecuación y comprobar "
                        "que el residuo es 0.",
            "codigo": "sp.checkodesol(edo, solucion)",
            "resultado": sp.latex(
                sp.checkodesol(edo_separable, general_separable)
            ),
        },
    ]


# ============================================================
# INTERFAZ
# ============================================================

def _tarjeta(titulo, texto):
    with st.container(border=True):
        st.markdown(f"**{titulo}**")
        st.write(texto)


def _seccion_que_es():
    st.header("1. ¿Qué es SymPy?")
    st.write(
        "SymPy es una biblioteca de Python para **cálculo simbólico**. Esto "
        "significa que trabaja con expresiones matemáticas exactas, igual que "
        "una persona que resuelve un ejercicio en el papel: maneja letras, "
        "fracciones, raíces y funciones sin convertirlas en números "
        "aproximados."
    )
    st.write(
        "Por ejemplo, si se le pide la raíz cuadrada de 8, SymPy responde "
        "2√2 y no 2.8284…; si se le pide la derivada de x², responde 2x."
    )

    st.table({
        "Característica": [
            "Tipo",
            "Lenguaje",
            "Licencia",
            "Resultados",
            "Uso en VanessaEDO",
        ],
        "Descripción": [
            "Biblioteca de álgebra computacional (cálculo simbólico).",
            "Escrita completamente en Python.",
            "Software libre y gratuito (licencia BSD).",
            "Exactos: fórmulas, fracciones y raíces.",
            "Herramienta obligatoria: resuelve y verifica cada ecuación.",
        ],
    })


def _seccion_como_funciona():
    st.header("3. ¿Cómo funciona?")
    st.write(
        "SymPy trabaja en cuatro etapas. Cada una se muestra con el código y "
        "el resultado que se obtiene en este momento:"
    )

    expresion = (x + 1) ** 2
    etapas = [
        ("1. Se declaran los símbolos",
         "Se le indica a Python que x es una variable matemática, no un número.",
         "x = sp.Symbol('x')", r"x"),
        ("2. Se construye una expresión",
         "Con los símbolos se escriben fórmulas exactas.",
         "expr = (x + 1)**2", sp.latex(expresion)),
        ("3. Se aplica una operación",
         "Derivar, integrar, expandir, simplificar o resolver.",
         "sp.expand(expr)", sp.latex(sp.expand(expresion))),
        ("4. Se obtiene un resultado exacto",
         "El resultado es otra expresión, que puede seguir usándose.",
         "sp.diff(sp.expand(expr), x)", sp.latex(sp.diff(sp.expand(expresion), x))),
    ]

    for titulo, texto, codigo, resultado in etapas:
        with st.container(border=True):
            st.markdown(f"**{titulo}**")
            st.write(texto)
            col_codigo, col_resultado = st.columns(2)
            col_codigo.code(codigo, language="python")
            with col_resultado:
                st.latex(resultado)

    st.subheader("Recorrido de una ecuación dentro de VanessaEDO")
    st.markdown(
        "1. **La persona escribe** la ecuación, por ejemplo `dy/dx = x*y`.\n"
        "2. **El analizador** convierte el texto en una expresión de SymPy y "
        "comprueba que sea matemática.\n"
        "3. **El motor del método** usa SymPy para separar, integrar, derivar "
        "y despejar.\n"
        "4. **SymPy verifica** sustituyendo la solución en la ecuación.\n"
        "5. **NumPy evalúa** la solución para la tabla y la gráfica."
    )


def _seccion_por_que():
    st.subheader("¿Por qué SymPy es el centro de VanessaEDO?")

    col1, col2 = st.columns(2)

    with col1:
        _tarjeta(
            "Resultados exactos",
            "Las soluciones salen como fórmulas, por ejemplo "
            "y = x/2 − 1/4 + (5/4)e^(−2x), no como números aproximados.",
        )
        _tarjeta(
            "Procedimiento paso a paso",
            "Calcula cada paso intermedio (separación, integrales, factor "
            "integrante, derivadas parciales) para mostrarlo en orden.",
        )
        _tarjeta(
            "Exigido por el cronograma",
            "Python, SymPy y NumPy son las herramientas obligatorias del "
            "proyecto.",
        )

    with col2:
        _tarjeta(
            "Verificación automática",
            "Cada solución se deriva y se sustituye en la ecuación; si el "
            "residuo es 0, está comprobada.",
        )
        _tarjeta(
            "Nada escrito a mano",
            "Los ejemplos se recalculan en cada ejecución: si cambia la "
            "ecuación, cambian el procedimiento y la respuesta.",
        )
        _tarjeta(
            "Detecta cuándo un método no aplica",
            "Comprueba si una ecuación es separable, lineal o exacta, y no "
            "inventa un factor integrante cuando no existe.",
        )


def _seccion_vida_real():
    st.subheader("SymPy en la vida real")
    st.write(
        "El cálculo simbólico se usa en ciencia, ingeniería y economía cada "
        "vez que se necesita una fórmula exacta. Estos problemas los resuelve "
        "SymPy en este momento:"
    )

    for aplicacion in _aplicaciones_reales_cache():
        with st.container(border=True):
            st.markdown(f"**{aplicacion['area']}**")
            st.write(aplicacion["problema"])
            col_codigo, col_resultado = st.columns(2)
            col_codigo.code(aplicacion["codigo"], language="python")
            with col_resultado:
                st.latex(aplicacion["resultado"])
            st.caption(aplicacion["explicacion"])

    st.markdown(
        "**Otros usos:** cálculo de estructuras, diseño de circuitos, "
        "robótica (cinemática), física teórica, criptografía y enseñanza de "
        "las matemáticas."
    )


def _seccion_ejemplo():
    st.header("6. Ejemplos resueltos")

    st.subheader("Resolver una ecuación diferencial paso a paso")
    st.write("Resolver la ecuación diferencial con la condición inicial:")
    st.latex(r"\frac{dy}{dx}=x\,y,\qquad y(0)=1")

    for numero, (titulo, codigo, resultado) in enumerate(
        _ejemplo_paso_a_paso_sympy_cache(), start=1
    ):
        st.markdown(f"**Paso {numero}. {titulo}**")
        col_codigo, col_resultado = st.columns(2)
        col_codigo.code(codigo, language="python")
        with col_resultado:
            st.latex(resultado)

    st.caption(
        "En el paso 3 SymPy escribe log(y); en los módulos del programa se "
        "muestra como ln|y| para que valga también si y < 0."
    )
    st.success(
        "Con siete instrucciones SymPy resolvió la ecuación, aplicó la "
        "condición inicial y comprobó que la solución es correcta."
    )


def _seccion_operaciones():
    st.header("5. Formulario y explicación de funciones")
    st.write(
        "Cada función de SymPy corresponde a una operación matemática. La "
        "columna «Sintaxis» muestra cómo se escribe en Python."
    )

    st.table({
        "Función": [
            "sp.Symbol / sp.symbols",
            "sp.diff",
            "sp.integrate",
            "sp.simplify",
            "sp.expand / sp.factor",
            "sp.solve",
            "sp.dsolve",
            "sp.checkodesol",
            "sp.lambdify",
        ],
        "Sintaxis": [
            "x = sp.Symbol('x')",
            "sp.diff(f, x)  ·  sp.diff(f, x, 2)",
            "sp.integrate(f, x)  ·  sp.integrate(f, (x, a, b))",
            "sp.simplify(f)",
            "sp.expand(f)  ·  sp.factor(f)",
            "sp.solve(f, x)",
            "sp.dsolve(ecuacion, y(x), ics={y(0): 1})",
            "sp.checkodesol(ecuacion, solucion)",
            "sp.lambdify(x, f, 'numpy')",
        ],
        "Qué hace": [
            "Crea variables matemáticas.",
            "Deriva (también derivadas parciales).",
            "Integra (indefinida o definida).",
            "Simplifica una expresión.",
            "Expande o factoriza.",
            "Resuelve ecuaciones algebraicas y sistemas.",
            "Resuelve ecuaciones diferenciales.",
            "Verifica la solución de una ecuación diferencial.",
            "Convierte una fórmula en una función de NumPy.",
        ],
        "Dónde se usa en VanessaEDO": [
            "Todos los módulos",
            "Exactas, no exactas, verificación",
            "Separables, lineales, factor integrante, exactas",
            "Todos los métodos",
            "Ejemplos y calculadora",
            "Constantes C, equilibrios de Lotka-Volterra",
            "Separables, lineales, laboratorio",
            "Verificación de soluciones",
            "Tablas y gráficas",
        ],
    })

    st.subheader("Explicación de las operaciones")
    st.latex(
        r"\frac{d}{dx}\big(f+g\big)=f'+g',\qquad "
        r"\frac{d}{dx}\big(u\,w\big)=u'w+uw'"
    )
    st.write(
        "Derivación: SymPy aplica las mismas reglas que se usan a mano "
        "(suma, producto, cociente y cadena)."
    )
    st.latex(r"\int\big(f+g\big)\,dx=\int f\,dx+\int g\,dx")
    st.write(
        "Integración: la integral de una suma se separa término a término; "
        "SymPy encuentra la antiderivada y no agrega la constante C."
    )
    st.latex(r"\frac{dy}{dx}=f(x,y)\;\Rightarrow\;y(x)=\ldots+C_1")
    st.write(
        "Ecuaciones diferenciales: dsolve identifica el tipo de ecuación "
        "(separable, lineal, exacta…) y aplica el método correspondiente; "
        "la constante C₁ se determina con una condición inicial."
    )


def _seccion_comparacion():
    st.subheader("Comparación entre SymPy y NumPy")

    st.table({
        "Aspecto": [
            "Tipo de cálculo",
            "Trabaja con",
            "Resultado",
            "Precisión",
            "Velocidad",
            "Ideal para",
            "En VanessaEDO",
        ],
        "SymPy": [
            "Simbólico",
            "Letras y fórmulas",
            "Una expresión exacta (2√2, 1/3, e^x)",
            "Exacta",
            "Más lento",
            "Derivar, integrar, despejar y demostrar",
            "Resolver y verificar las ecuaciones",
        ],
        "NumPy": [
            "Numérico",
            "Números y arreglos",
            "Números decimales (2.8284…, 0.3333…)",
            "Aproximada (unos 16 dígitos)",
            "Muy rápido",
            "Evaluar millones de valores, simular y graficar",
            "Tablas, gráficas, Lotka-Volterra y validación",
        ],
    })

    st.subheader("Los mismos problemas resueltos de las dos formas")

    filas = _comparacion_sympy_numpy_cache()
    st.dataframe(
        {
            "Problema": [f["problema"] for f in filas],
            "SymPy (exacto)": [f["sympy_texto"] for f in filas],
            "NumPy (aproximado)": [f"{f['numpy']:.10f}" for f in filas],
            "Diferencia": [f"{f['error']:.2e}" for f in filas],
        },
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "La integral numérica usa la regla del trapecio con 11 puntos y la "
        "derivada numérica una diferencia centrada con h = 0.001: por eso "
        "aparece un pequeño error que SymPy no tiene."
    )
    st.info(
        "Conclusión: no compiten, se complementan. SymPy encuentra la "
        "solución exacta y NumPy la convierte en números para tablas, "
        "gráficas y simulaciones."
    )


def _seccion_en_modulos():
    st.subheader("SymPy en cada módulo de VanessaEDO")
    st.write(
        "Esta es la operación de SymPy que hace cada parte del programa. "
        "Los resultados se calculan ahora mismo, no están escritos a mano."
    )

    for paso in _sympy_en_cada_modulo_cache():
        with st.container(border=True):
            st.markdown(f"**{paso['modulo']}** · `{paso['funciones']}`")
            st.caption(paso["para_que"])
            col_codigo, col_resultado = st.columns(2)
            col_codigo.code(paso["codigo"], language="python")
            with col_resultado:
                st.latex(paso["resultado"])


def _cargar_ejemplo_calculadora():
    nombre = st.session_state.get("sympy_calc_ejemplo")
    if nombre in EJEMPLOS_CALCULADORA:
        expresion, operacion, valor = EJEMPLOS_CALCULADORA[nombre]
        st.session_state["sympy_calc_expresion"] = expresion
        st.session_state["sympy_calc_operacion"] = operacion
        st.session_state["sympy_calc_variable"] = "x"
        st.session_state["sympy_calc_valor"] = valor or ""
        st.session_state["sympy_calc_resultado"] = None
        st.session_state["sympy_calc_error"] = None


def _seccion_operaciones_simbolicas():
    st.header("4. Operaciones simbólicas")
    st.write(
        "Estas son las operaciones básicas de SymPy. Cada resultado se "
        "calcula en este momento a partir del código que se muestra."
    )

    for ejemplo in _ejemplos_guiados_cache():
        with st.expander(ejemplo["titulo"]):
            st.caption(ejemplo["explicacion"])
            col_codigo, col_resultado = st.columns(2)
            col_codigo.code(ejemplo["codigo"], language="python")
            with col_resultado:
                st.latex(ejemplo["resultado"])


def _seccion_calculadora():
    st.header("7. Calculadora simbólica")
    st.write(
        "Escribe o pega una expresión, elige la operación y pulsa "
        "**Calcular**. También puedes elegir un ejemplo de la lista: se "
        "cargará en la pizarra y podrás modificarlo."
    )

    for clave, valor in (
        ("sympy_calc_expresion", "x^2*sin(x)"),
        ("sympy_calc_operacion", OPERACIONES[0]),
        ("sympy_calc_variable", "x"),
        ("sympy_calc_valor", ""),
    ):
        st.session_state.setdefault(clave, valor)

    with st.container(border=True):
        st.markdown("**Pizarra de SymPy**")

        st.text_input(
            "Escribe o pega una expresión matemática:",
            key="sympy_calc_expresion",
            help="Usa * para multiplicar y ^ o ** para potencias. Funciones: "
                 "sin, cos, tan, exp, ln, sqrt. Para una ecuación diferencial "
                 "escribe solo el lado derecho f(x, y).",
        )

        st.selectbox(
            "Ejemplos (seleccionar carga la expresión y la operación):",
            ["— Selecciona un ejemplo —", *EJEMPLOS_CALCULADORA],
            key="sympy_calc_ejemplo",
            on_change=_cargar_ejemplo_calculadora,
        )

        col_op, col_var = st.columns([3, 1])
        operacion = col_op.selectbox(
            "Operación", OPERACIONES, key="sympy_calc_operacion"
        )
        variable = col_var.selectbox(
            "Variable", list(VARIABLES), key="sympy_calc_variable"
        )

        if operacion == "Sustituir un valor":
            st.text_input(
                f"Valor de {variable}:", key="sympy_calc_valor",
                placeholder="Ejemplo: 2, 1/2, pi",
            )

        texto = st.session_state["sympy_calc_expresion"]

        try:
            st.markdown("**Vista previa**")
            st.latex(sp.latex(leer_expresion(texto)))
        except Exception:
            st.caption("Completa la expresión para ver la vista previa.")

        if st.button(
            "CALCULAR CON SYMPY", type="primary", width="stretch",
            key="sympy_calc_boton",
        ):
            try:
                st.session_state["sympy_calc_resultado"] = operar(
                    texto, operacion, variable,
                    st.session_state.get("sympy_calc_valor"),
                )
                st.session_state["sympy_calc_error"] = None
            except Exception as error:
                st.session_state["sympy_calc_resultado"] = None
                st.session_state["sympy_calc_error"] = str(error)

    if st.session_state.get("sympy_calc_error"):
        st.error(st.session_state["sympy_calc_error"])

    _seccion_resultados_paso_a_paso(st.session_state.get("sympy_calc_resultado"))


def _seccion_resultados_paso_a_paso(r):
    st.header("8. Resultados paso a paso")

    if not r:
        st.info(
            "Aquí aparecerá el desarrollo cuando pulses «Calcular con SymPy»."
        )
        return

    st.markdown("**Expresión ingresada**")
    st.latex(sp.latex(r["expresion"]))

    st.markdown(f"**Operación seleccionada:** {r['operacion'].lower()}")
    st.latex(r["notacion"])

    st.markdown("**Instrucción de SymPy utilizada**")
    st.code(r["codigo"], language="python")

    st.markdown("**Desarrollo paso a paso**")
    for numero, (descripcion, formula) in enumerate(r["pasos"], start=1):
        st.markdown(f"{numero}. {descripcion}")
        st.latex(formula)

    st.markdown("**Resultado simbólico**")
    resultado = r["resultado"]
    if isinstance(resultado, list):
        if resultado and all(isinstance(e, sp.Equality) for e in resultado):
            for solucion in resultado:
                st.latex(sp.latex(solucion))
        elif resultado:
            st.latex(
                sp.latex(r["variable"]) + r"\in\left\{"
                + ",\\;".join(sp.latex(s) for s in resultado) + r"\right\}"
            )
        else:
            st.info("SymPy no encontró soluciones.")
    else:
        st.latex(r"\boxed{" + sp.latex(resultado) + "}")

    if r["operacion"] == "Integrar":
        st.caption("A toda antiderivada se le suma una constante C.")
    if r["operacion"] == "Simplificar":
        st.caption(
            "Las simplificaciones son válidas donde la expresión original "
            "está definida (por ejemplo, x ≠ 1 en (x² − 1)/(x − 1))."
        )

    if r["comprobacion"] is True:
        st.success("Verificación: el resultado es correcto.")
    elif r["comprobacion"] is False:
        st.warning("La verificación simbólica no fue concluyente.")

    datos = tabla_y_grafica(r)
    if datos is not None:
        import pandas as pd

        tabla, grafica = datos
        st.markdown("**Tabla de valores y gráfica (evaluadas con NumPy)**")
        col_tabla, col_grafica = st.columns([1, 2])
        with col_tabla:
            st.dataframe(
                pd.DataFrame(tabla).round(4), hide_index=True, width="stretch"
            )
        with col_grafica:
            st.line_chart(
                pd.DataFrame(grafica), x="x",
                y=["Expresión original", "Resultado"],
            )
        st.caption(
            "Se comparan la expresión original y el resultado en los mismos "
            "valores de x."
        )


def _seccion_para_que_sirve():
    st.header("2. ¿Para qué sirve?")
    st.write(
        "SymPy sirve para hacer con la computadora el mismo trabajo "
        "algebraico que se hace a mano: simplificar, expandir, factorizar, "
        "derivar, integrar, resolver ecuaciones y ecuaciones diferenciales, "
        "sustituir valores y verificar resultados, siempre de forma exacta."
    )
    _seccion_por_que()
    _seccion_vida_real()
    _seccion_en_modulos()


def render_modulo_sympy():
    st.title("Módulo SymPy · cálculo simbólico")
    st.caption(
        "SymPy es la herramienta que resuelve, explica y verifica cada "
        "ecuación del proyecto."
    )

    _seccion_que_es()
    _seccion_para_que_sirve()
    _seccion_como_funciona()
    _seccion_comparacion()
    _seccion_operaciones_simbolicas()
    _seccion_operaciones()
    _seccion_ejemplo()

    st.divider()
    _seccion_calculadora()

    st.divider()
    with st.expander("Laboratorio de ecuaciones diferenciales con gráfica"):
        render_laboratorio_edo_sympy()


# ============================================================
# CACHÉ: los ejemplos fijos se calculan una sola vez
# ============================================================

_aplicaciones_reales_cache = st.cache_data(show_spinner=False, max_entries=64)(aplicaciones_reales)
_comparacion_sympy_numpy_cache = st.cache_data(show_spinner=False, max_entries=64)(comparacion_sympy_numpy)
_sympy_en_cada_modulo_cache = st.cache_data(show_spinner=False, max_entries=64)(sympy_en_cada_modulo)
_ejemplos_guiados_cache = st.cache_data(show_spinner=False, max_entries=64)(ejemplos_guiados)
_ejemplo_paso_a_paso_sympy_cache = st.cache_data(show_spinner=False, max_entries=64)(ejemplo_paso_a_paso_sympy)
