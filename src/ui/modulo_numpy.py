"""
Módulo NumPy: qué es, evaluación de soluciones y validación
numérica de ecuaciones diferenciales.

La lógica (euler, rk4, validar_numericamente) no usa Streamlit
y se prueba por separado.
"""

import numpy as np
import pandas as pd
import sympy as sp
import streamlit as st

from src.core.parser import parsear_expresion, x, y
from src.numerico.evaluador_numpy import evaluar_solucion


EJEMPLOS_EDO = {
    "y' = x·y,  y(0) = 1": ("x*y", 0.0, 1.0, 2.0),
    "y' = −2y + x,  y(0) = 1": ("-2*y + x", 0.0, 1.0, 3.0),
    "y' = y·(1 − y),  y(0) = 0.1 (logística)": ("y*(1-y)", 0.0, 0.1, 8.0),
    "y' = cos(x)·y,  y(0) = 2": ("cos(x)*y", 0.0, 2.0, 6.0),
}


# ============================================================
# LÓGICA
# ============================================================

TIPOS_CALCULO = (
    "Evaluar una función f(x) en un intervalo",
    "Estadística de un conjunto de datos",
    "Operaciones entre dos vectores",
    "Operaciones con matrices",
)

OPERACIONES_MATRICES = (
    "Suma A + B",
    "Resta A − B",
    "Producto matricial A · B",
    "Transpuesta de A",
    "Determinante de A",
    "Inversa de A",
    "Resolver el sistema A · x = b",
)

EJEMPLOS_NUMPY = {
    "Función: solución y = 2·e^(3x) entre 0 y 2": (
        TIPOS_CALCULO[0], {"numpy_formula": "2*exp(3*x)", "numpy_inicio": 0.0,
                           "numpy_fin": 2.0, "numpy_cantidad": 11}),
    "Función: oscilación sin(x)·e^(−x/5) entre 0 y 20": (
        TIPOS_CALCULO[0], {"numpy_formula": "sin(x)*exp(-x/5)", "numpy_inicio": 0.0,
                           "numpy_fin": 20.0, "numpy_cantidad": 41}),
    "Datos: notas de un curso": (
        TIPOS_CALCULO[1], {"numpy_datos": "3.5, 4.2, 2.8, 4.8, 3.9, 4.5, 3.1, 4.0"}),
    "Datos: temperaturas de una semana (°C)": (
        TIPOS_CALCULO[1], {"numpy_datos": "18.5, 21.0, 23.4, 22.1, 19.8, 24.6, 25.2"}),
    "Vectores: fuerzas (3, 4, 0) y (1, 2, 2)": (
        TIPOS_CALCULO[2], {"numpy_vector_a": "3, 4, 0", "numpy_vector_b": "1, 2, 2"}),
    "Matrices: producto de dos matrices 2×2": (
        TIPOS_CALCULO[3], {"numpy_matriz_a": "1, 2; 3, 4", "numpy_matriz_b": "5, 6; 7, 8",
                           "numpy_matriz_operacion": OPERACIONES_MATRICES[2]}),
    "Matrices: sistema 2x + y = 5, x + 3y = 10": (
        TIPOS_CALCULO[3], {"numpy_matriz_a": "2, 1; 1, 3", "numpy_matriz_b": "5; 10",
                           "numpy_matriz_operacion": OPERACIONES_MATRICES[6]}),
    "Matrices: inversa de una matriz 3×3": (
        TIPOS_CALCULO[3], {"numpy_matriz_a": "2, 0, 1; 1, 3, 2; 1, 1, 2",
                           "numpy_matriz_b": "1, 0, 0; 0, 1, 0; 0, 0, 1",
                           "numpy_matriz_operacion": OPERACIONES_MATRICES[5]}),
}


def leer_numeros(texto):
    """Convierte un texto como '1, 2.5; 3' en un arreglo de NumPy."""
    partes = [p for p in str(texto).replace(";", ",").replace("\n", ",").split(",")
              if p.strip()]
    if not partes:
        raise ValueError("Escribe al menos un número.")
    try:
        datos = np.array([float(p) for p in partes], dtype=float)
    except ValueError as error:
        raise ValueError(
            "Solo se permiten números separados por comas (usa punto decimal)."
        ) from error
    if not np.all(np.isfinite(datos)):
        raise ValueError("Los datos deben ser números finitos.")
    return datos


def estadistica(texto):
    """Estadística descriptiva de un conjunto de datos con NumPy."""
    datos = leer_numeros(texto)
    if datos.size < 2:
        raise ValueError("Escribe al menos dos datos.")

    return {
        "datos": datos,
        "pasos": [
            ("Se crea el arreglo", "datos = np.array([...])",
             np.array2string(datos, precision=3)),
            ("Se cuentan los datos", "datos.size", str(datos.size)),
            ("Suma de todos los valores", "np.sum(datos)", f"{np.sum(datos):.4f}"),
            ("Promedio (suma / cantidad)", "np.mean(datos)", f"{np.mean(datos):.4f}"),
            ("Mediana (valor central ordenado)", "np.median(datos)",
             f"{np.median(datos):.4f}"),
            ("Mínimo y máximo", "np.min(datos), np.max(datos)",
             f"{np.min(datos):.4f}, {np.max(datos):.4f}"),
            ("Desviación estándar (dispersión)", "np.std(datos)",
             f"{np.std(datos):.4f}"),
            ("Datos ordenados", "np.sort(datos)",
             np.array2string(np.sort(datos), precision=3)),
        ],
        "media": float(np.mean(datos)),
        "desviacion": float(np.std(datos)),
        "minimo": float(np.min(datos)),
        "maximo": float(np.max(datos)),
    }


def leer_matriz(texto, nombre="A"):
    """
    Convierte un texto como '1, 2; 3, 4' en una matriz de NumPy.
    Las filas se separan con ; (o salto de línea) y los valores con comas
    o espacios. Acepta coma decimal escrita como 2,5 solo si se separan
    los valores con espacios.
    """
    filas = [f for f in str(texto).replace("\n", ";").split(";") if f.strip()]
    if not filas:
        raise ValueError(f"Escribe la matriz {nombre}: filas separadas por ; "
                         "y valores separados por comas, por ejemplo 1, 2; 3, 4.")
    try:
        matriz = [[float(v) for v in f.replace(",", " ").split()] for f in filas]
    except ValueError:
        raise ValueError(f"La matriz {nombre} contiene valores que no son "
                         "números. Ejemplo válido: 1, 2; 3, 4.")
    columnas = {len(f) for f in matriz}
    if len(columnas) != 1 or 0 in columnas:
        raise ValueError(f"Todas las filas de la matriz {nombre} deben tener "
                         "la misma cantidad de valores.")
    return np.array(matriz, dtype=float)


def operar_matrices(texto_a, texto_b, operacion):
    """
    Aplica una operación de álgebra lineal con NumPy y devuelve los datos,
    el resultado y la lista de pasos (título, código, resultado).
    """
    if operacion not in OPERACIONES_MATRICES:
        raise ValueError(f"Operación no reconocida: {operacion}")
    A = leer_matriz(texto_a, "A")
    usa_b = operacion in OPERACIONES_MATRICES[:3] + (OPERACIONES_MATRICES[6],)
    B = leer_matriz(texto_b, "B" if operacion != OPERACIONES_MATRICES[6] else "b") if usa_b else None
    f = lambda m: np.array2string(np.asarray(m), precision=4, suppress_small=True)
    pasos = [("Se crea la matriz A", "A = np.array([...])", f"{f(A)}  forma {A.shape}")]
    if B is not None:
        pasos.append(("Se crea " + ("el vector b" if operacion == OPERACIONES_MATRICES[6] else "la matriz B"),
                      "b = np.array([...])" if operacion == OPERACIONES_MATRICES[6] else "B = np.array([...])",
                      f"{f(B)}  forma {B.shape}"))
    interpretacion = ""

    if operacion in OPERACIONES_MATRICES[:2]:
        if A.shape != B.shape:
            raise ValueError(f"Para sumar o restar, A y B deben tener la misma forma "
                             f"(A es {A.shape[0]}×{A.shape[1]} y B es {B.shape[0]}×{B.shape[1]}).")
        signo = "+" if operacion == OPERACIONES_MATRICES[0] else "-"
        resultado = A + B if signo == "+" else A - B
        pasos.append((f"Se opera elemento a elemento: c_ij = a_ij {signo} b_ij",
                      f"C = A {signo} B", f(resultado)))
        interpretacion = ("Cada elemento del resultado se obtiene operando los "
                          "elementos que están en la misma posición.")
    elif operacion == OPERACIONES_MATRICES[2]:
        if A.shape[1] != B.shape[0]:
            raise ValueError(f"Para multiplicar A·B, el número de columnas de A "
                             f"({A.shape[1]}) debe ser igual al de filas de B ({B.shape[0]}).")
        resultado = A @ B
        c00 = " + ".join(f"{A[0, k]:g}·{B[k, 0]:g}" for k in range(A.shape[1]))
        pasos.append(("Cada elemento es fila de A por columna de B. Por ejemplo c₁₁:",
                      "C[0, 0] = np.dot(A[0, :], B[:, 0])", f"{c00} = {resultado[0, 0]:g}"))
        pasos.append(("Producto matricial completo", "C = A @ B", f(resultado)))
        interpretacion = (f"El resultado tiene {A.shape[0]} filas (las de A) y "
                          f"{B.shape[1]} columnas (las de B). El producto de "
                          "matrices no es conmutativo: en general A·B ≠ B·A.")
    elif operacion == OPERACIONES_MATRICES[3]:
        resultado = A.T
        pasos.append(("Las filas pasan a ser columnas", "A.T", f(resultado)))
        interpretacion = (f"A es {A.shape[0]}×{A.shape[1]} y su transpuesta es "
                          f"{resultado.shape[0]}×{resultado.shape[1]}.")
    else:
        if A.shape[0] != A.shape[1]:
            raise ValueError(f"La operación «{operacion}» necesita una matriz "
                             f"cuadrada; A es {A.shape[0]}×{A.shape[1]}.")
        det = float(np.linalg.det(A))
        pasos.append(("Se calcula el determinante", "np.linalg.det(A)", f"{det:.6g}"))
        if operacion == OPERACIONES_MATRICES[4]:
            resultado = np.array([[det]])
            interpretacion = ("El determinante es distinto de cero: A es invertible "
                              "y el sistema A·x = b tiene solución única."
                              if abs(det) > 1e-12 else
                              "El determinante es cero: A no es invertible (sus "
                              "filas son linealmente dependientes).")
        else:
            if abs(det) < 1e-12:
                raise ValueError("El determinante de A es 0: la matriz no es "
                                 "invertible y el sistema no tiene solución única.")
            if operacion == OPERACIONES_MATRICES[5]:
                resultado = np.linalg.inv(A)
                pasos.append(("Se calcula la inversa", "np.linalg.inv(A)", f(resultado)))
                comprobacion = A @ resultado
                pasos.append(("Comprobación: A · A⁻¹ debe dar la identidad",
                              "A @ np.linalg.inv(A)", f(np.round(comprobacion, 10))))
                interpretacion = ("Al multiplicar A por su inversa se obtiene la "
                                  "matriz identidad, lo que confirma el resultado.")
            else:
                if B.shape[0] != A.shape[0] or B.shape[1] != 1:
                    raise ValueError(f"b debe ser una columna con {A.shape[0]} "
                                     "valores, escritos como 5; 10.")
                resultado = np.linalg.solve(A, B)
                pasos.append(("Se resuelve el sistema", "x = np.linalg.solve(A, b)", f(resultado)))
                residuo = A @ resultado - B
                pasos.append(("Comprobación: A · x − b debe ser cero",
                              "A @ x - b", f(np.round(residuo, 10))))
                interpretacion = ("La solución x satisface todas las ecuaciones del "
                                  "sistema: al sustituirla, A·x − b da cero.")

    return {"A": A, "B": B, "operacion": operacion, "resultado": np.atleast_2d(resultado),
            "pasos": pasos, "interpretacion": interpretacion}


def operar_vectores(texto_a, texto_b):
    """Operaciones elemento a elemento y producto punto entre dos vectores."""
    a, b = leer_numeros(texto_a), leer_numeros(texto_b)
    if a.size != b.size:
        raise ValueError(
            f"Los vectores deben tener la misma cantidad de componentes "
            f"(a tiene {a.size} y b tiene {b.size})."
        )
    producto_punto = float(np.dot(a, b))
    norma_a, norma_b = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    coseno = producto_punto / (norma_a * norma_b) if norma_a and norma_b else None
    angulo = float(np.degrees(np.arccos(np.clip(coseno, -1, 1)))) if coseno is not None else None

    return {
        "a": a,
        "b": b,
        "pasos": [
            ("Suma componente a componente", "a + b", np.array2string(a + b, precision=4)),
            ("Resta componente a componente", "a - b", np.array2string(a - b, precision=4)),
            ("Producto componente a componente", "a * b", np.array2string(a * b, precision=4)),
            ("Producto punto (suma de a*b)", "np.dot(a, b)", f"{producto_punto:.4f}"),
            ("Longitud (norma) de cada vector", "np.linalg.norm(a), np.linalg.norm(b)",
             f"{norma_a:.4f}, {norma_b:.4f}"),
            ("Ángulo entre los vectores",
             "np.degrees(np.arccos(np.dot(a,b)/(|a||b|)))",
             f"{angulo:.2f}°" if angulo is not None else "no definido"),
        ],
        "producto_punto": producto_punto,
        "angulo": angulo,
    }


def euler(f, x0, y0, xf, pasos):
    """Método de Euler: y_{n+1} = y_n + h·f(x_n, y_n)."""
    xs = np.linspace(x0, xf, pasos + 1)
    h = xs[1] - xs[0]
    ys = np.empty_like(xs)
    ys[0] = y0

    for n in range(pasos):
        ys[n + 1] = ys[n] + h * f(xs[n], ys[n])

    return xs, ys


def rk4(f, x0, y0, xf, pasos):
    """Runge-Kutta de cuarto orden."""
    xs = np.linspace(x0, xf, pasos + 1)
    h = xs[1] - xs[0]
    ys = np.empty_like(xs)
    ys[0] = y0

    for n in range(pasos):
        k1 = f(xs[n], ys[n])
        k2 = f(xs[n] + h / 2, ys[n] + h / 2 * k1)
        k3 = f(xs[n] + h / 2, ys[n] + h / 2 * k2)
        k4 = f(xs[n] + h, ys[n] + h * k3)
        ys[n + 1] = ys[n] + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

    return xs, ys


def solucion_exacta(expresion, x0, y0):
    """
    Resuelve y' = f(x,y), y(x0) = y0 con SymPy. Devuelve la expresión
    de y(x) o None si dsolve no encuentra una solución explícita.
    """
    Y = sp.Function("y")
    ecuacion = sp.Eq(Y(x).diff(x), expresion.subs(y, Y(x)))
    x0s, y0s = sp.nsimplify(x0), sp.nsimplify(y0)

    try:
        solucion = sp.dsolve(ecuacion, Y(x), ics={Y(x0s): y0s})
    except Exception:
        return None

    ramas = solucion if isinstance(solucion, list) else [solucion]

    for rama in ramas:
        if not isinstance(rama, sp.Equality) or rama.rhs.has(Y):
            continue
        if sp.simplify(rama.rhs.subs(x, x0s) - y0s) == 0:
            return rama.rhs

    return None


def validar_numericamente(texto_f, x0, y0, xf, pasos):
    """
    Compara Euler y RK4 (NumPy) con la solución exacta (SymPy).
    También estima el orden de cada método duplicando los pasos.
    """
    if pasos < 2:
        raise ValueError("Se necesitan al menos 2 pasos.")

    if xf <= x0:
        raise ValueError("El valor final de x debe ser mayor que x₀.")

    expresion = parsear_expresion(texto_f)
    f = sp.lambdify((x, y), expresion, "numpy")

    xs, y_euler = euler(f, x0, y0, xf, pasos)
    _, y_rk4 = rk4(f, x0, y0, xf, pasos)

    if not (np.all(np.isfinite(y_euler)) and np.all(np.isfinite(y_rk4))):
        raise ValueError(
            "La aproximación numérica produjo valores infinitos; "
            "reduce el intervalo o aumenta los pasos."
        )

    exacta = solucion_exacta(expresion, x0, y0)
    resultado = {
        "expresion": expresion,
        "x": xs,
        "euler": y_euler,
        "rk4": y_rk4,
        "exacta": exacta,
        "y_exacta": None,
        "error_euler": None,
        "error_rk4": None,
        "orden_euler": None,
        "orden_rk4": None,
        "h": float(xs[1] - xs[0]),
    }

    if exacta is None:
        return resultado

    g = sp.lambdify(x, exacta, "numpy")
    y_exacta = np.asarray(g(xs), dtype=float) * np.ones_like(xs)

    resultado["y_exacta"] = y_exacta
    resultado["error_euler"] = float(np.max(np.abs(y_euler - y_exacta)))
    resultado["error_rk4"] = float(np.max(np.abs(y_rk4 - y_exacta)))

    # Orden observado con el error máximo en la malla:
    # error(h) / error(h/2) ≈ 2^p
    xs2, y_euler2 = euler(f, x0, y0, xf, 2 * pasos)
    _, y_rk42 = rk4(f, x0, y0, xf, 2 * pasos)
    y_exacta2 = np.asarray(g(xs2), dtype=float) * np.ones_like(xs2)

    e1 = resultado["error_euler"]
    e2 = float(np.max(np.abs(y_euler2 - y_exacta2)))
    r1 = resultado["error_rk4"]
    r2 = float(np.max(np.abs(y_rk42 - y_exacta2)))

    if e2 > 0 and e1 > 0:
        resultado["orden_euler"] = float(np.log2(e1 / e2))
    if r2 > 1e-14 and r1 > 1e-14:
        resultado["orden_rk4"] = float(np.log2(r1 / r2))

    return resultado


# ============================================================
# INTERFAZ
# ============================================================

def numpy_en_cada_modulo():
    """
    Muestra, módulo por módulo, la operación de NumPy que realiza
    VanessaEDO y su resultado calculado en este momento.
    """
    xs = np.linspace(0, 2, 5)
    g = sp.lambdify(x, sp.exp(x**2 / 2), "numpy")

    # Un paso de RK4 del modelo Lotka-Volterra con los valores por defecto.
    alpha, beta, delta, gamma = 0.10, 0.02, 0.01, 0.10

    def campo(u):
        presas, depredadores = u
        return np.array([
            alpha * presas - beta * presas * depredadores,
            delta * presas * depredadores - gamma * depredadores,
        ])

    u0 = np.array([40.0, 9.0])
    h = 0.1
    k1 = campo(u0)
    k2 = campo(u0 + h / 2 * k1)
    k3 = campo(u0 + h / 2 * k2)
    k4 = campo(u0 + h * k3)
    u1 = u0 + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

    aproximado = np.array([1.0, 1.13, 1.65])
    exacto = g(np.array([0.0, 0.5, 1.0]))

    return [
        {
            "modulo": "Tablas de valores de los métodos",
            "funciones": "linspace, lambdify",
            "para_que": "Generar los valores de x y evaluar la solución "
                        "que encontró SymPy (aquí y = e^(x²/2)).",
            "codigo": "xs = np.linspace(0, 2, 5)\n"
                      "g = sp.lambdify(x, sp.exp(x**2/2), 'numpy')\n"
                      "g(xs)",
            "resultado": np.array2string(g(xs), precision=4),
        },
        {
            "modulo": "Gráficas",
            "funciones": "linspace, isfinite",
            "para_que": "Calcular cientos de puntos de la curva y descartar "
                        "los que no son números reales finitos.",
            "codigo": "np.isfinite(np.array([1.0, np.inf, np.nan]))",
            "resultado": np.array2string(
                np.isfinite(np.array([1.0, np.inf, np.nan]))
            ),
        },
        {
            "modulo": "Modelo Lotka-Volterra (un paso de RK4)",
            "funciones": "array, operaciones vectoriales",
            "para_que": "Avanzar el estado u = (presas, depredadores) un paso "
                        "h = 0.1 con las cuatro pendientes de RK4.",
            "codigo": "u0 = np.array([40.0, 9.0])\n"
                      "u1 = u0 + h/6*(k1 + 2*k2 + 2*k3 + k4)",
            "resultado": np.array2string(u1, precision=4),
        },
        {
            "modulo": "Validación numérica",
            "funciones": "abs, max",
            "para_que": "Medir el error máximo entre una aproximación y la "
                        "solución exacta.",
            "codigo": "np.max(np.abs(aproximado - exacto))",
            "resultado": f"{float(np.max(np.abs(aproximado - exacto))):.4f}",
        },
        {
            "modulo": "Resumen de resultados",
            "funciones": "min, max, mean",
            "para_que": "Obtener valores mínimos, máximos y promedios para "
                        "la interpretación.",
            "codigo": "np.min(g(xs)), np.max(g(xs)), np.mean(g(xs))",
            "resultado": ", ".join(
                f"{float(v):.4f}"
                for v in (np.min(g(xs)), np.max(g(xs)), np.mean(g(xs)))
            ),
        },
    ]


def datos_vida_real():
    """Datos de los ejemplos de la vida real, calculados con NumPy."""
    # Temperaturas de una semana (°C): estadística básica.
    temperaturas = np.array([18.5, 21.0, 23.4, 22.1, 19.8, 24.6, 25.2])

    # Interés compuesto continuo: capital = 1000·e^(0.05·t)
    anios = np.arange(0, 11, 2)
    capital = 1000 * np.exp(0.05 * anios)

    # Enfriamiento de un café: T(t) = 22 + 68·e^(−0.08·t)
    minutos = np.linspace(0, 40, 9)
    temperatura_cafe = 22 + 68 * np.exp(-0.08 * minutos)

    return {
        "temperaturas": temperaturas,
        "dias": ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"],
        "anios": anios,
        "capital": capital,
        "minutos": minutos,
        "temperatura_cafe": temperatura_cafe,
    }


def familia_de_soluciones(constantes=(-2, -1, 0.5, 1, 2), puntos=200):
    """Evalúa y = C·e^(x²/2) para varias constantes C con NumPy."""
    xs = np.linspace(-2, 2, puntos)
    return xs, {f"C = {c:g}": c * np.exp(xs**2 / 2) for c in constantes}


def _tarjeta(titulo, texto):
    with st.container(border=True):
        st.markdown(f"**{titulo}**")
        st.write(texto)


def _seccion_que_es():
    st.header("1. ¿Qué es NumPy?")
    st.write(
        "NumPy (Numerical Python) es la biblioteca de Python para **cálculo "
        "numérico**. Su objeto principal es el **arreglo** (ndarray): una "
        "lista de números del mismo tipo sobre la que se opera de una sola "
        "vez, sin escribir bucles, de forma mucho más rápida que con las "
        "listas normales de Python."
    )
    st.write(
        "Mientras SymPy responde con fórmulas exactas, NumPy responde con "
        "números: por eso es la herramienta que convierte las soluciones en "
        "tablas, gráficas y simulaciones."
    )
    st.table({
        "Característica": [
            "Tipo",
            "Objeto principal",
            "Licencia",
            "Resultados",
            "Uso en VanessaEDO",
        ],
        "Descripción": [
            "Biblioteca de cálculo numérico.",
            "Arreglo de n dimensiones (ndarray).",
            "Software libre y gratuito (licencia BSD).",
            "Números decimales con unos 16 dígitos de precisión.",
            "Herramienta obligatoria: tablas, gráficas, simulación y "
            "validación.",
        ],
    })


def _seccion_por_que():
    st.subheader("¿Por qué NumPy es necesario en VanessaEDO?")

    col1, col2 = st.columns(2)

    with col1:
        _tarjeta("Tablas de valores",
                 "Evalúa cada solución en muchos puntos para construir las "
                 "tablas de resultados.")
        _tarjeta("Gráficas",
                 "Calcula los cientos de puntos que forman cada curva, campo "
                 "de pendientes y curva de nivel.")
        _tarjeta("Exigido por el cronograma",
                 "Python, SymPy y NumPy son las herramientas obligatorias "
                 "del proyecto.")

    with col2:
        _tarjeta("Simulación",
                 "El modelo Lotka-Volterra no tiene fórmula explícita; NumPy "
                 "lo resuelve paso a paso con Runge-Kutta de cuarto orden.")
        _tarjeta("Validación numérica",
                 "Compara aproximaciones con la solución exacta y mide el "
                 "error.")
        _tarjeta("Control de errores",
                 "Detecta valores infinitos o indefinidos antes de mostrar "
                 "un resultado.")


def _seccion_vida_real():
    st.subheader("NumPy en la vida real")
    st.write(
        "NumPy se usa en ciencia de datos, ingeniería, finanzas, medicina y "
        "videojuegos: siempre que hay muchos números que procesar. Estos "
        "ejemplos se calculan ahora mismo:"
    )

    d = _datos_vida_real_cache()

    st.markdown("#### Meteorología: temperaturas de una semana")
    col_tabla, col_grafica = st.columns([1, 2])
    with col_tabla:
        st.dataframe(
            pd.DataFrame({"Día": d["dias"], "Temperatura (°C)": d["temperaturas"]}),
            hide_index=True,
            width="stretch",
        )
    with col_grafica:
        st.bar_chart(
            pd.DataFrame({"Día": d["dias"], "Temperatura (°C)": d["temperaturas"]}),
            x="Día",
            y="Temperatura (°C)",
            sort=False,
        )
    col1, col2, col3 = st.columns(3)
    col1.metric("Promedio · np.mean", f"{np.mean(d['temperaturas']):.2f} °C")
    col2.metric("Máxima · np.max", f"{np.max(d['temperaturas']):.1f} °C")
    col3.metric("Desviación · np.std", f"{np.std(d['temperaturas']):.2f} °C")

    st.markdown("#### Finanzas: interés compuesto continuo")
    st.latex(r"C(t)=1000\,e^{0.05\,t}")
    col_tabla, col_grafica = st.columns([1, 2])
    tabla_capital = pd.DataFrame({
        "Año": d["anios"],
        "Capital ($)": np.round(d["capital"], 2),
    })
    with col_tabla:
        st.dataframe(tabla_capital, hide_index=True, width="stretch")
    with col_grafica:
        st.line_chart(tabla_capital, x="Año", y="Capital ($)")
    st.caption(
        "NumPy evalúa la fórmula para todos los años a la vez: "
        "1000*np.exp(0.05*anios)."
    )

    st.markdown("#### Física: enfriamiento de un café")
    st.latex(r"T(t)=22+68\,e^{-0.08\,t}")
    tabla_cafe = pd.DataFrame({
        "Minuto": d["minutos"],
        "Temperatura (°C)": np.round(d["temperatura_cafe"], 2),
    })
    col_tabla, col_grafica = st.columns([1, 2])
    with col_tabla:
        st.dataframe(tabla_cafe, hide_index=True, width="stretch")
    with col_grafica:
        st.line_chart(tabla_cafe, x="Minuto", y="Temperatura (°C)")
    st.caption(
        "Es la solución de la ley de enfriamiento de Newton, una ecuación de "
        "variables separables; NumPy la convierte en datos."
    )


def _seccion_ejemplo():
    st.header("7. Evaluación numérica")

    st.subheader("Ejemplo resuelto paso a paso")
    st.write(
        "Construir la tabla y la gráfica de la solución y = e^(x²/2) de la "
        "ecuación y' = x·y con y(0) = 1."
    )

    xs = np.linspace(0, 2, 9)
    funcion = sp.lambdify(x, sp.exp(x**2 / 2), "numpy")
    ys = funcion(xs)

    pasos = [
        ("Generar los valores de x", "xs = np.linspace(0, 2, 9)",
         np.array2string(xs, precision=2)),
        ("Convertir la fórmula de SymPy en función de NumPy",
         "f = sp.lambdify(x, sp.exp(x**2/2), 'numpy')", "función lista"),
        ("Evaluar todos los puntos a la vez", "ys = f(xs)",
         np.array2string(ys, precision=4)),
        ("Comprobar que todos los valores son finitos",
         "np.all(np.isfinite(ys))", str(bool(np.all(np.isfinite(ys))))),
        ("Calcular un resumen", "np.min(ys), np.max(ys), np.mean(ys)",
         f"{np.min(ys):.4f}, {np.max(ys):.4f}, {np.mean(ys):.4f}"),
    ]

    for numero, (titulo, codigo, resultado) in enumerate(pasos, start=1):
        st.markdown(f"**Paso {numero}. {titulo}**")
        col_codigo, col_resultado = st.columns(2)
        col_codigo.code(codigo, language="python")
        col_resultado.code(resultado)

    st.markdown("**Paso 6. Construir la tabla y la gráfica**")
    tabla = pd.DataFrame({"x": xs, "y(x)": np.round(ys, 4)})
    col_tabla, col_grafica = st.columns([1, 2])
    with col_tabla:
        st.dataframe(tabla, hide_index=True, width="stretch")
    with col_grafica:
        st.line_chart(tabla, x="x", y="y(x)")


def _seccion_graficas():
    st.header("9. Gráficas")

    st.subheader("Familia de soluciones")
    st.write(
        "La solución general de y' = x·y es y = C·e^(x²/2). Con NumPy se "
        "evalúa para varios valores de C y se dibujan todas las curvas: cada "
        "una es una solución distinta."
    )

    xs, curvas = _familia_de_soluciones_cache()
    datos = pd.DataFrame({"x": xs, **curvas})
    st.line_chart(datos, x="x", y=list(curvas))
    st.caption(
        "Las curvas con C > 0 están arriba del eje x y las de C < 0 abajo; "
        "ninguna se cruza, porque por cada punto pasa una sola solución."
    )


def _seccion_en_modulos():
    st.subheader("NumPy en cada módulo de VanessaEDO")
    st.write(
        "Esta es la operación de NumPy que hace cada parte del programa. "
        "Los resultados se calculan ahora mismo."
    )

    for paso in _numpy_en_cada_modulo_cache():
        with st.container(border=True):
            st.markdown(f"**{paso['modulo']}** · `{paso['funciones']}`")
            st.caption(paso["para_que"])
            col_codigo, col_resultado = st.columns(2)
            col_codigo.code(paso["codigo"], language="python")
            col_resultado.code(paso["resultado"])


def _seccion_evaluador():
    st.subheader("Evaluar una función f(x)")

    formula = st.text_input(
        "Escribe la función y(x):",
        key="numpy_formula",
        help="Ejemplos: 2*exp(3*x), x^2 + 3*x + 2, sin(x)",
    )

    col1, col2, col3 = st.columns(3)
    inicio = col1.number_input("Valor inicial de x", value=0.0, key="numpy_inicio")
    fin = col2.number_input("Valor final de x", value=2.0, key="numpy_fin")
    cantidad = col3.number_input(
        "Cantidad de puntos", min_value=2, max_value=10000, value=20,
        step=1, key="numpy_cantidad",
    )

    if st.button(
        "EVALUAR SOLUCIÓN NUMÉRICAMENTE", type="primary", width="stretch",
        key="numpy_evaluar",
    ):
        try:
            if not formula.strip():
                raise ValueError("Debes ingresar una expresión matemática.")

            expresion = parsear_expresion(formula)

            if expresion.has(y):
                raise ValueError(
                    "La función debe depender solo de x (es una solución y(x))."
                )

            valores_x, valores_y = evaluar_solucion(
                expresion, inicio, fin, int(cantidad)
            )

            st.session_state["numpy_resultado"] = {
                "x": valores_x.tolist(),
                "y": valores_y.tolist(),
                "expresion": expresion,
            }

        except Exception as error:
            st.session_state["numpy_resultado"] = None
            st.error("No fue posible realizar la evaluación numérica.")
            st.caption(str(error))

    resultado = st.session_state.get("numpy_resultado")

    if resultado is None:
        st.info(
            "Ingresa una función y presiona el botón para obtener su "
            "evaluación numérica."
        )
        return

    st.latex("y(x)=" + sp.latex(resultado["expresion"]))

    tabla = pd.DataFrame({"x": resultado["x"], "y(x)": resultado["y"]})

    col_tabla, col_grafica = st.columns([1, 2])

    with col_tabla:
        st.dataframe(tabla, width="stretch", hide_index=True)
        st.download_button(
            "DESCARGAR TABLA EN CSV",
            data=tabla.to_csv(index=False).encode("utf-8"),
            file_name="resultados_numpy.csv",
            mime="text/csv",
            width="stretch",
        )

    with col_grafica:
        st.line_chart(tabla, x="x", y="y(x)", width="stretch")

    col1, col2, col3 = st.columns(3)
    col1.metric("Valor mínimo", f"{min(resultado['y']):.6f}")
    col2.metric("Valor máximo", f"{max(resultado['y']):.6f}")
    col3.metric("Puntos evaluados", len(resultado["x"]))


def _seccion_validacion():
    st.subheader("Validación numérica: Euler y RK4 frente a la solución exacta")
    st.write(
        "Se resuelve y' = f(x, y) de dos formas: de manera **exacta** con "
        "SymPy y de manera **aproximada** con NumPy (métodos de Euler y RK4). "
        "La diferencia entre ambas mide el error numérico."
    )

    st.latex(
        r"\text{Euler: } y_{n+1}=y_n+h\,f(x_n,y_n)\qquad"
        r"\text{RK4: } y_{n+1}=y_n+\tfrac h6(k_1+2k_2+2k_3+k_4)"
    )

    nombre = st.selectbox(
        "Ecuación", list(EJEMPLOS_EDO), key="numpy_validacion_ejemplo"
    )
    texto_f, x0, y0, xf = EJEMPLOS_EDO[nombre]
    pasos = st.slider(
        "Número de pasos n", min_value=5, max_value=200, value=20,
        key="numpy_validacion_pasos",
    )

    try:
        r = _validar_numericamente_cache(texto_f, x0, y0, xf, pasos)
    except Exception as error:
        st.error(str(error))
        return

    if r["exacta"] is not None:
        st.latex(r"\text{Solución exacta (SymPy): } y=" + sp.latex(r["exacta"]))

    datos = {"x": r["x"], "Euler": r["euler"], "RK4": r["rk4"]}

    if r["y_exacta"] is not None:
        datos["Exacta"] = r["y_exacta"]

    tabla = pd.DataFrame(datos)
    st.line_chart(tabla, x="x", width="stretch")

    if r["y_exacta"] is not None:
        col1, col2, col3 = st.columns(3)
        col1.metric("Paso h", f"{r['h']:.4f}")
        col2.metric("Error máximo Euler", f"{r['error_euler']:.2e}")
        col3.metric("Error máximo RK4", f"{r['error_rk4']:.2e}")

        if r["orden_euler"] and r["orden_rk4"]:
            st.info(
                f"Al duplicar los pasos, el error de Euler baja unas "
                f"{2 ** r['orden_euler']:.1f} veces (orden ≈ {r['orden_euler']:.2f}) "
                f"y el de RK4 unas {2 ** r['orden_rk4']:.1f} veces "
                f"(orden ≈ {r['orden_rk4']:.2f}). La teoría predice órdenes 1 y 4."
            )

        muestra = tabla.iloc[:: max(1, len(tabla) // 10)].copy()
        muestra["|error Euler|"] = (muestra["Euler"] - muestra["Exacta"]).abs()
        muestra["|error RK4|"] = (muestra["RK4"] - muestra["Exacta"]).abs()
        st.dataframe(muestra.round(8), hide_index=True, width="stretch")
    else:
        st.info("SymPy no encontró una solución explícita; se comparan solo los métodos numéricos.")


def _bloque_codigo(titulo, explicacion, codigo, resultado):
    with st.container(border=True):
        st.markdown(f"**{titulo}**")
        if explicacion:
            st.caption(explicacion)
        col_codigo, col_resultado = st.columns(2)
        col_codigo.code(codigo, language="python")
        col_resultado.code(resultado)


def _seccion_para_que_sirve():
    st.header("2. ¿Para qué sirve?")
    st.write(
        "NumPy sirve para trabajar con muchos números a la vez: evaluar "
        "funciones en cientos de puntos, calcular estadísticas, operar con "
        "vectores y matrices, simular sistemas que cambian en el tiempo y "
        "preparar los datos de tablas y gráficas."
    )
    _seccion_por_que()
    _seccion_vida_real()


def _seccion_como_funciona_numpy():
    st.header("3. ¿Cómo funciona?")
    st.write(
        "La idea central es la **vectorización**: en lugar de recorrer una "
        "lista número por número con un bucle, NumPy aplica la operación a "
        "todo el arreglo de una sola vez. El código es más corto y mucho más "
        "rápido."
    )

    col_bucle, col_numpy = st.columns(2)
    with col_bucle:
        st.markdown("**Python con bucle**")
        st.code(
            "valores = []\nfor x in [0, 1, 2, 3]:\n    valores.append(x**2)",
            language="python",
        )
    with col_numpy:
        st.markdown("**NumPy (vectorizado)**")
        st.code("xs = np.array([0, 1, 2, 3])\nxs**2", language="python")
        st.code(np.array2string(np.array([0, 1, 2, 3]) ** 2))

    st.subheader("De SymPy a NumPy")
    st.write(
        "SymPy entrega la solución como fórmula exacta; sp.lambdify la "
        "convierte en una función de NumPy que se evalúa sobre un arreglo."
    )
    st.code(
        "sol = 2*sp.exp(3*x)                 # SymPy: fórmula exacta\n"
        "g = sp.lambdify(x, sol, 'numpy')    # NumPy: función numérica\n"
        "g(np.linspace(0, 2, 5))",
        language="python",
    )
    g = sp.lambdify(x, 2 * sp.exp(3 * x), "numpy")
    st.code(np.array2string(g(np.linspace(0, 2, 5)), precision=3))

    st.subheader("Diferencias entre SymPy y NumPy")
    st.table({
        "Aspecto": [
            "Tipo de cálculo",
            "Trabaja con",
            "Resultado",
            "Precisión",
            "Ejemplo: ∫₀¹ x² dx",
            "En VanessaEDO",
        ],
        "SymPy": [
            "Simbólico",
            "Letras y fórmulas",
            "Expresiones exactas",
            "Exacta",
            "1/3",
            "Resolver, explicar y verificar",
        ],
        "NumPy": [
            "Numérico",
            "Arreglos de números",
            "Números decimales",
            "Aproximada (unos 16 dígitos)",
            "≈ 0.3350 (trapecio, 11 puntos)",
            "Tablas, gráficas, simulación y validación",
        ],
    })
    st.info(
        "NumPy no deriva ni integra de forma simbólica: trabaja con valores. "
        "Por eso en el proyecto SymPy encuentra la solución exacta y NumPy la "
        "convierte en números."
    )


def _seccion_arreglos():
    st.header("4. Arreglos y vectores")
    st.write(
        "Un arreglo (ndarray) es una colección ordenada de números del mismo "
        "tipo. Un arreglo de una dimensión es un vector; de dos, una matriz."
    )

    xs = np.linspace(0, 1, 5)
    matriz = np.array([[1, 2], [3, 4]])
    ejemplos = [
        ("Crear un vector a partir de una lista", None,
         "v = np.array([2, 4, 6, 8])", np.array2string(np.array([2, 4, 6, 8]))),
        ("Valores equiespaciados en un intervalo",
         "linspace(inicio, fin, cantidad): se usa para las tablas y gráficas.",
         "np.linspace(0, 1, 5)", np.array2string(xs)),
        ("Valores con un paso fijo", "arange(inicio, fin, paso): el fin no se incluye.",
         "np.arange(0, 10, 2)", np.array2string(np.arange(0, 10, 2))),
        ("Una matriz", None, "M = np.array([[1, 2], [3, 4]])", np.array2string(matriz)),
        ("Forma y tamaño", None, "M.shape, M.size", f"{matriz.shape}, {matriz.size}"),
        ("Acceder a elementos", "Los índices empiezan en 0.",
         "v[0], v[-1], v[1:3]", "2, 8, [4 6]"),
    ]
    for titulo, explicacion, codigo, resultado in ejemplos:
        _bloque_codigo(titulo, explicacion, codigo, resultado)


def _seccion_operaciones_numpy():
    st.header("5. Operaciones matemáticas")
    st.write(
        "Las operaciones se aplican elemento a elemento: el primer número con "
        "el primero, el segundo con el segundo, y así sucesivamente."
    )

    a = np.array([1, 2, 3])
    b = np.array([4, 5, 6])
    st.latex(r"a=(1,\,2,\,3),\qquad b=(4,\,5,\,6)")

    st.table({
        "Operación": ["Suma", "Resta", "Producto", "División", "Potencia",
                      "Producto punto", "Escalar por vector"],
        "Código": ["a + b", "a - b", "a * b", "b / a", "a ** 2",
                   "np.dot(a, b)", "3 * a"],
        "Resultado": [
            np.array2string(a + b), np.array2string(a - b),
            np.array2string(a * b), np.array2string(b / a, precision=3),
            np.array2string(a ** 2), str(int(np.dot(a, b))),
            np.array2string(3 * a),
        ],
    })
    st.caption(
        "El producto punto suma los productos: 1·4 + 2·5 + 3·6 = 32."
    )


def _seccion_funciones_numpy():
    st.header("6. Funciones matemáticas")
    st.write(
        "NumPy incluye las funciones matemáticas habituales y las aplica a "
        "todo el arreglo. También tiene funciones para resumir datos."
    )

    xs = np.array([0, np.pi / 6, np.pi / 2, np.pi])
    st.table({
        "Función": ["np.sin", "np.cos", "np.exp", "np.log", "np.sqrt"],
        "Para qué sirve": [
            "Seno (ondas, oscilaciones)",
            "Coseno",
            "Exponencial (crecimiento y decaimiento)",
            "Logaritmo natural",
            "Raíz cuadrada",
        ],
        "Ejemplo": [
            "np.sin([0, π/6, π/2, π])",
            "np.cos([0, π/6, π/2, π])",
            "np.exp([0, 1, 2])",
            "np.log([1, e, e²])",
            "np.sqrt([4, 9, 16])",
        ],
        "Resultado": [
            np.array2string(np.sin(xs), precision=3, suppress_small=True),
            np.array2string(np.cos(xs), precision=3, suppress_small=True),
            np.array2string(np.exp([0, 1, 2]), precision=3),
            np.array2string(np.log([1, np.e, np.e ** 2]), precision=3),
            np.array2string(np.sqrt([4, 9, 16])),
        ],
    })

    datos = np.array([4.0, 7.0, 1.0, 9.0, 5.0])
    st.markdown("**Funciones de resumen** sobre datos = [4, 7, 1, 9, 5]")
    st.table({
        "Función": ["np.sum", "np.mean", "np.median", "np.min / np.max", "np.std"],
        "Resultado": [
            f"{np.sum(datos):g}", f"{np.mean(datos):g}", f"{np.median(datos):g}",
            f"{np.min(datos):g} / {np.max(datos):g}", f"{np.std(datos):.4f}",
        ],
    })


def _seccion_tablas():
    st.header("8. Tablas")
    st.write(
        "Con un arreglo de valores de x y la función evaluada se construye "
        "una tabla. NumPy también puede estimar la pendiente en cada punto "
        "(np.gradient) para comparar con la derivada exacta."
    )

    xs = np.linspace(0, 2, 9)
    ys = np.exp(xs ** 2 / 2)
    pendiente_numerica = np.gradient(ys, xs)
    pendiente_exacta = xs * ys

    tabla = pd.DataFrame({
        "x": xs,
        "y = e^(x²/2)": ys,
        "Pendiente numérica (np.gradient)": pendiente_numerica,
        "Pendiente exacta x·y": pendiente_exacta,
    }).round(4)

    st.dataframe(tabla, hide_index=True, width="stretch")
    st.download_button(
        "DESCARGAR TABLA EN CSV",
        data=tabla.to_csv(index=False).encode("utf-8"),
        file_name="tabla_numpy.csv",
        mime="text/csv",
        key="numpy_tabla_csv",
    )
    error = np.max(np.abs(pendiente_numerica - pendiente_exacta))
    st.caption(
        f"La pendiente numérica se acerca a la exacta x·y (de la ecuación "
        f"y' = x·y); la mayor diferencia es {error:.3f}, y disminuye si se "
        "usan más puntos."
    )


def _seccion_aplicaciones_edo():
    st.header("10. Aplicaciones en ecuaciones diferenciales")
    st.write(
        "En VanessaEDO, NumPy convierte las soluciones de las ecuaciones "
        "diferenciales en datos, simula el modelo Lotka-Volterra y comprueba "
        "los métodos numéricos comparándolos con la solución exacta."
    )
    _seccion_en_modulos()
    _seccion_validacion()


def _cargar_ejemplo_numpy():
    nombre = st.session_state.get("numpy_ejemplo")
    if nombre in EJEMPLOS_NUMPY:
        tipo, valores = EJEMPLOS_NUMPY[nombre]
        st.session_state["numpy_calc_tipo"] = tipo
        for clave, valor in valores.items():
            st.session_state[clave] = valor
        st.session_state["numpy_resultado"] = None
        st.session_state["numpy_calc_resultado"] = None


def _mostrar_pasos(pasos):
    for numero, (titulo, codigo, resultado) in enumerate(pasos, start=1):
        st.markdown(f"**Paso {numero}. {titulo}**")
        col_codigo, col_resultado = st.columns(2)
        col_codigo.code(codigo, language="python")
        col_resultado.code(resultado)


def _seccion_calculadora_numpy():
    st.header("11. Calculadora numérica interactiva")
    st.write(
        "Elige el tipo de cálculo, escribe tus datos o selecciona un ejemplo. "
        "Se muestran los datos, cada operación de NumPy, el resultado, la "
        "tabla, la gráfica y su interpretación."
    )

    st.session_state.setdefault("numpy_calc_tipo", TIPOS_CALCULO[0])
    st.session_state.setdefault("numpy_datos", "3.5, 4.2, 2.8, 4.8, 3.9")
    st.session_state.setdefault("numpy_vector_a", "3, 4, 0")
    st.session_state.setdefault("numpy_vector_b", "1, 2, 2")
    st.session_state.setdefault("numpy_matriz_a", "1, 2; 3, 4")
    st.session_state.setdefault("numpy_matriz_b", "5, 6; 7, 8")
    st.session_state.setdefault("numpy_matriz_operacion", OPERACIONES_MATRICES[2])

    st.selectbox(
        "Ejemplos (seleccionar carga los datos):",
        ["— Selecciona un ejemplo —", *EJEMPLOS_NUMPY],
        key="numpy_ejemplo",
        on_change=_cargar_ejemplo_numpy,
    )

    tipo = st.radio(
        "Tipo de cálculo", TIPOS_CALCULO, key="numpy_calc_tipo",
        horizontal=True,
    )

    if tipo == TIPOS_CALCULO[0]:
        _seccion_evaluador()
        return

    if tipo == TIPOS_CALCULO[1]:
        st.text_area(
            "Escribe o pega los datos separados por comas:",
            key="numpy_datos", height=80,
        )
        if st.button("CALCULAR ESTADÍSTICA", type="primary",
                     width="stretch", key="numpy_estadistica_boton"):
            try:
                st.session_state["numpy_calc_resultado"] = (
                    "estadistica", estadistica(st.session_state["numpy_datos"])
                )
            except ValueError as error:
                st.session_state["numpy_calc_resultado"] = None
                st.error(str(error))
    elif tipo == TIPOS_CALCULO[3]:
        st.caption("Escribe cada matriz con las filas separadas por punto y "
                   "coma y los valores separados por comas. Ejemplo: 1, 2; 3, 4.")
        st.selectbox("Operación", OPERACIONES_MATRICES, key="numpy_matriz_operacion")
        col_a, col_b = st.columns(2)
        col_a.text_input("Matriz A:", key="numpy_matriz_a")
        col_b.text_input("Matriz B (o vector b para el sistema):", key="numpy_matriz_b")
        if st.button("OPERAR MATRICES", type="primary", width="stretch",
                     key="numpy_matrices_boton"):
            try:
                st.session_state["numpy_calc_resultado"] = (
                    "matrices",
                    operar_matrices(st.session_state["numpy_matriz_a"],
                                    st.session_state["numpy_matriz_b"],
                                    st.session_state["numpy_matriz_operacion"]),
                )
            except (ValueError, np.linalg.LinAlgError) as error:
                st.session_state["numpy_calc_resultado"] = None
                st.error(str(error))
    else:
        col_a, col_b = st.columns(2)
        col_a.text_input("Vector a (componentes separadas por comas):",
                         key="numpy_vector_a")
        col_b.text_input("Vector b:", key="numpy_vector_b")
        if st.button("OPERAR VECTORES", type="primary",
                     width="stretch", key="numpy_vectores_boton"):
            try:
                st.session_state["numpy_calc_resultado"] = (
                    "vectores",
                    operar_vectores(
                        st.session_state["numpy_vector_a"],
                        st.session_state["numpy_vector_b"],
                    ),
                )
            except ValueError as error:
                st.session_state["numpy_calc_resultado"] = None
                st.error(str(error))

    guardado = st.session_state.get("numpy_calc_resultado")
    if not guardado:
        return

    clase, r = guardado

    if clase == "estadistica" and tipo == TIPOS_CALCULO[1]:
        st.markdown("**Datos ingresados**")
        st.code(np.array2string(r["datos"], precision=3))
        st.markdown("**Procedimiento con NumPy**")
        _mostrar_pasos(r["pasos"])

        tabla = pd.DataFrame({
            "N.º": np.arange(1, r["datos"].size + 1),
            "Dato": r["datos"],
            "Diferencia con el promedio": np.round(r["datos"] - r["media"], 4),
        })
        col_tabla, col_grafica = st.columns([1, 2])
        with col_tabla:
            st.dataframe(tabla, hide_index=True, width="stretch")
        with col_grafica:
            st.bar_chart(tabla, x="N.º", y="Dato")
        st.info(
            f"Interpretación: el promedio es {r['media']:.4g} y los datos se "
            f"alejan de él, en promedio, {r['desviacion']:.4g} unidades "
            f"(desviación estándar). El rango va de {r['minimo']:.4g} a "
            f"{r['maximo']:.4g}."
        )

    elif clase == "matrices" and tipo == TIPOS_CALCULO[3]:
        _mostrar_resultado_matrices(r)

    elif clase == "vectores" and tipo == TIPOS_CALCULO[2]:
        st.markdown("**Datos ingresados**")
        st.code(
            f"a = {np.array2string(r['a'])}\nb = {np.array2string(r['b'])}"
        )
        st.markdown("**Procedimiento con NumPy**")
        _mostrar_pasos(r["pasos"])
        tabla = pd.DataFrame({
            "Componente": np.arange(1, r["a"].size + 1),
            "a": r["a"],
            "b": r["b"],
            "a + b": r["a"] + r["b"],
            "a · b (componente)": r["a"] * r["b"],
        })
        st.dataframe(tabla, hide_index=True, width="stretch")
        st.bar_chart(tabla, x="Componente", y=["a", "b"], stack=False)
        if r["angulo"] is not None:
            relacion = (
                "perpendiculares" if abs(r["producto_punto"]) < 1e-12
                else "forman un ángulo agudo" if r["producto_punto"] > 0
                else "forman un ángulo obtuso"
            )
            st.info(
                f"Interpretación: el producto punto es {r['producto_punto']:.4g}, "
                f"así que los vectores {relacion} ({r['angulo']:.2f}°)."
            )


def _mostrar_resultado_matrices(r):
    st.markdown("**Datos ingresados**")
    st.code(f"A =\n{np.array2string(r['A'], precision=4)}"
            + (f"\n\nB =\n{np.array2string(r['B'], precision=4)}" if r["B"] is not None else ""))
    st.markdown(f"**Operación:** {r['operacion']}")
    st.markdown("**Procedimiento con NumPy**")
    _mostrar_pasos(r["pasos"])
    resultado = r["resultado"]
    tabla = pd.DataFrame(resultado, columns=[f"Columna {j + 1}" for j in range(resultado.shape[1])])
    tabla.insert(0, "Fila", [f"Fila {i + 1}" for i in range(resultado.shape[0])])
    col_tabla, col_grafica = st.columns([1, 1.2])
    with col_tabla:
        st.markdown("**Resultado**")
        st.dataframe(tabla, hide_index=True, width="stretch")
    with col_grafica:
        import plotly.graph_objects as go
        figura = go.Figure(go.Heatmap(
            z=resultado[::-1], x=list(tabla.columns[1:]), y=list(tabla["Fila"][::-1]),
            text=np.round(resultado[::-1], 4), texttemplate="%{text}",
            colorscale="Purples", showscale=False))
        figura.update_layout(title="Mapa de valores del resultado", height=300,
                             margin=dict(t=40, l=10, r=10, b=10))
        st.plotly_chart(figura, width="stretch")
    st.info("Interpretación: " + r["interpretacion"])


def render_modulo_numpy():
    st.title("Módulo NumPy · cálculo numérico")
    st.caption(
        "NumPy convierte las soluciones exactas de SymPy en tablas, "
        "gráficas y simulaciones."
    )

    _seccion_que_es()
    _seccion_para_que_sirve()
    _seccion_como_funciona_numpy()
    _seccion_arreglos()
    _seccion_operaciones_numpy()
    _seccion_funciones_numpy()
    _seccion_ejemplo()
    _seccion_tablas()
    _seccion_graficas()
    _seccion_aplicaciones_edo()

    st.divider()
    _seccion_calculadora_numpy()


# ============================================================
# CACHÉ: los ejemplos fijos se calculan una sola vez
# ============================================================

_datos_vida_real_cache = st.cache_data(show_spinner=False, max_entries=64)(datos_vida_real)
_familia_de_soluciones_cache = st.cache_data(show_spinner=False, max_entries=64)(familia_de_soluciones)
_numpy_en_cada_modulo_cache = st.cache_data(show_spinner=False, max_entries=64)(numpy_en_cada_modulo)
_validar_numericamente_cache = st.cache_data(show_spinner=False, max_entries=64)(validar_numericamente)
