
import re
import sympy as sp

from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)


# ============================================================
# 1. VARIABLES Y SÍMBOLOS MATEMÁTICOS
# ============================================================

x, y = sp.symbols("x y", real=True)

# Símbolos internos para representar los diferenciales.
DX, DY = sp.symbols("DX DY")

# Funciones matemáticas generales.
f = sp.Function("f")
g = sp.Function("g")
M = sp.Function("M")
N = sp.Function("N")
P = sp.Function("P")
Q = sp.Function("Q")


# ============================================================
# 2. TRANSFORMACIONES DE SYMPY
# ============================================================

TRANSFORMACIONES = (
    standard_transformations
    + (
        implicit_multiplication_application,
        convert_xor,
    )
)

# Entorno global limitado para el análisis de expresiones.
# No se habilitan las funciones integradas de Python.
DICCIONARIO_GLOBAL = {
    "__builtins__": {},
    "Symbol": sp.Symbol,
    "Integer": sp.Integer,
    "Rational": sp.Rational,
    "Float": sp.Float,
    "Function": sp.Function,
    "factorial": sp.factorial,
}

# Funciones y símbolos matemáticos permitidos.
DICCIONARIO_LOCAL = {
    "x": x,
    "y": y,

    "sin": sp.sin,
    "sen": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,

    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,

    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,

    "Abs": sp.Abs,
    "abs": sp.Abs,

    "exp": sp.exp,
    "sqrt": sp.sqrt,
    "log": sp.log,
    "ln": sp.log,

    "pi": sp.pi,
    "E": sp.E,
    "e": sp.E,
    "oo": sp.oo,

    "f": f,
    "g": g,
    "M": M,
    "N": N,
    "P": P,
    "Q": Q,

    "DX": DX,
    "DY": DY,
}


# Letras que se aceptan como constantes simbólicas. Quedan fuera las
# reservadas: x, y (variables), d (diferenciales), e (número de Euler),
# i (unidad imaginaria) y t (variable de tiempo).
LETRAS_CONSTANTES = set("abchjklmnopqrsuvwzABCDFGHIJKLORSTUVWXYZ") - set(
    DICCIONARIO_LOCAL
)


# ============================================================
# 3. PARSEO SEGURO DE EXPRESIONES
# ============================================================

def _parsear_expresion_segura(texto, locales_adicionales=None):
    """
    Convierte una cadena matemática en una expresión SymPy.

    Solamente permite:
    - Números.
    - Variables registradas.
    - Operadores matemáticos.
    - Funciones incluidas en el diccionario local.
    - Multiplicación implícita.
    - Potencias con ^ o **.

    No permite importar módulos ni ejecutar nombres arbitrarios.
    """

    if not isinstance(texto, str):
        raise ValueError(
            "La expresión matemática debe ser una cadena de texto."
        )

    texto = texto.strip()

    if not texto:
        raise ValueError("La expresión matemática está vacía.")

    locales = dict(DICCIONARIO_LOCAL)

    if locales_adicionales:
        locales.update(locales_adicionales)

    # Ecuaciones de segundo orden (y'').
    if "'" in texto or "′" in texto:
        raise ValueError(
            "La ecuación parece ser de segundo orden (contiene y''). "
            "VanessaEDO trabaja con ecuaciones diferenciales de primer orden."
        )

    # Comprobar los caracteres permitidos.
    if not re.fullmatch(
        r"[A-Za-z0-9_+\-*/^().,\s]+",
        texto,
    ):
        raise ValueError(
            "La expresión contiene caracteres que no forman parte "
            "de la sintaxis matemática permitida."
        )

    # Coma decimal: 3,5 -> 3.5 (solo entre dígitos).
    texto = re.sub(r"(?<=\d),(?=\d)", ".", texto)

    # Multiplicación implícita entre letras: xy -> x*y, 2kx -> 2*k*x.
    # Solo se separan nombres desconocidos formados por letras sueltas
    # permitidas; las funciones (sen, exp, ...) no se modifican.
    def _separar(coincidencia):
        nombre = coincidencia.group(0)
        if nombre in locales:
            return nombre
        # Se divide en símbolos conocidos (pi, x, y, e o constantes de una
        # letra) eligiendo siempre la coincidencia más larga.
        simbolos = {"pi", "x", "y", "e", "E"} | LETRAS_CONSTANTES
        partes, i = [], 0
        while i < len(nombre):
            for largo in (2, 1):
                trozo = nombre[i:i + largo]
                if len(trozo) == largo and trozo in simbolos:
                    partes.append(trozo)
                    i += largo
                    break
            else:
                return nombre
        return "*".join(partes) if len(partes) > 1 else nombre

    texto = re.sub(r"[A-Za-z]+", _separar, texto)

    # Identificar los nombres utilizados.
    nombres = set(
        re.findall(r"[A-Za-z_][A-Za-z0-9_]*", texto)
    )

    desconocidos = nombres.difference(locales)

    # Letras sueltas (k, a, b, m, ...) se aceptan como constantes.
    for nombre in list(desconocidos):
        if nombre in LETRAS_CONSTANTES:
            locales[nombre] = sp.Symbol(nombre, real=True)
            desconocidos.discard(nombre)

    if desconocidos:
        raise ValueError(
            "La expresión contiene nombres que no se reconocen: "
            + ", ".join(sorted(desconocidos))
            + ". Usa x e y como variables, letras sueltas (k, a, b...) "
            "como constantes y funciones como sin, cos, exp, ln o sqrt."
        )

    try:
        return parse_expr(
            texto,
            local_dict=locales,
            global_dict=DICCIONARIO_GLOBAL,
            transformations=TRANSFORMACIONES,
            evaluate=True,
        )

    except Exception as error:
        raise ValueError(
            "No fue posible interpretar la expresión matemática."
        ) from error


# ============================================================
# 4. NORMALIZACIÓN DE TEXTO MATEMÁTICO
# ============================================================

def normalizar_texto(texto):
    """
    Normaliza expresiones matemáticas copiadas desde:

    - Teclado.
    - Navegador.
    - Documentos PDF.
    - Páginas web.
    - Editores matemáticos.

    Convierte símbolos visuales y algunas expresiones LaTeX
    sencillas a una sintaxis compatible con SymPy.
    """

    if texto is None:
        return ""

    texto = str(texto).strip()

    if not texto:
        return ""

    # √x o √2 sin paréntesis → √(x), √(2)
    texto = re.sub(r"√\s*([A-Za-z0-9_.]+)", r"√(\1)", texto)

    # Valor absoluto con barras: |x - 1| → abs(x - 1)
    texto = re.sub(r"\|([^|]+)\|", r"abs(\1)", texto)

    # Derivada y variables escritas en mayúsculas: Dy/Dx = X*Y
    texto = re.sub(r"\bd\s*y\s*/\s*d\s*x\b", "dy/dx", texto,
                   flags=re.IGNORECASE)
    texto = re.sub(r"\bY\s*'", "y'", texto)
    texto = re.sub(r"\bX\b", "x", texto)
    texto = re.sub(r"\bY\b", "y", texto)

    # --------------------------------------------------------
    # FUNCIONES ESCRITAS EN MAYÚSCULAS O MINÚSCULAS
    # --------------------------------------------------------

    funciones = {
        "sin": "sin",
        "sen": "sin",
        "cos": "cos",
        "tan": "tan",
        "ln": "log",
        "exp": "exp",
    }

    for anterior, nuevo in funciones.items():
        texto = re.sub(
            rf"\b{anterior}\b",
            nuevo,
            texto,
            flags=re.IGNORECASE,
        )

    # Normalizar pi como símbolo, sin modificar palabras
    # que contengan esas letras.
    texto = re.sub(
        r"\bpi\b",
        "pi",
        texto,
        flags=re.IGNORECASE,
    )

    # --------------------------------------------------------
    # SÍMBOLOS VISUALES
    # --------------------------------------------------------

    reemplazos = {
        "−": "-",
        "–": "-",
        "—": "-",

        "×": "*",
        "·": "*",
        "∙": "*",

        "÷": "/",

        "′": "'",
        "’": "'",

        "²": "^2",
        "³": "^3",

        "√": "sqrt",

        "\\cdot": "*",
        "\\times": "*",
        "\\div": "/",

        "\\left": "",
        "\\right": "",

        "\\ln": "log",
        "\\sin": "sin",
        "\\cos": "cos",
        "\\tan": "tan",

        "π": " pi ",
        "ℯ": "E",
        "∞": "oo",

        "$": "",
    }

    for anterior, nuevo in reemplazos.items():
        texto = texto.replace(anterior, nuevo)

    # --------------------------------------------------------
    # FRACCIÓN DE DERIVADA: \frac{dy}{dx}
    # --------------------------------------------------------

    texto = re.sub(
        r"\\frac\s*\{\s*d\s*y\s*\}\s*\{\s*d\s*x\s*\}",
        "dy/dx",
        texto,
        flags=re.IGNORECASE,
    )

    # --------------------------------------------------------
    # FRACCIONES SENCILLAS EN LATEX
    # Ejemplo: \frac{1}{y} -> (1)/(y)
    # --------------------------------------------------------

    patron_fraccion = re.compile(
        r"\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}"
    )

    for _ in range(10):
        nuevo = patron_fraccion.sub(
            r"(\1)/(\2)",
            texto,
        )

        if nuevo == texto:
            break

        texto = nuevo

    # --------------------------------------------------------
    # POTENCIAS LATEX
    # Ejemplo: x^{2} -> x^(2)
    # --------------------------------------------------------

    texto = re.sub(
        r"\^\{([^{}]+)\}",
        r"^(\1)",
        texto,
    )

    # --------------------------------------------------------
    # CONVERTIR LLAVES RESTANTES
    # --------------------------------------------------------

    texto = texto.replace("{", "(")
    texto = texto.replace("}", ")")

    # --------------------------------------------------------
    # ESPACIOS
    # --------------------------------------------------------

    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


# ============================================================
# 5. RESOLVER DERIVADAS DESPUÉS DE UNA IGUALDAD
# ============================================================

def _resolver_derivada_despues_de_igualdad(texto):
    """
    Resuelve ecuaciones como:

        dy/dx + y = x

        y' + 2*y = x

        3*dy/dx - y = 0

    Despeja dy/dx o y'.
    """

    texto = normalizar_texto(texto)

    texto = re.sub(
        r"dy\s*/\s*dx",
        "DER",
        texto,
        flags=re.IGNORECASE,
    )

    texto = re.sub(
        r"\by\s*'\s*",
        "DER",
        texto,
    )

    if "=" not in texto:
        raise ValueError(
            "La ecuación debe contener el signo '=' para despejar dy/dx."
        )

    if texto.count("=") != 1:
        raise ValueError(
            "La ecuación debe contener una sola igualdad."
        )

    izquierdo, derecho = texto.split("=", 1)

    derivada = sp.Symbol("DER")

    locales = dict(DICCIONARIO_LOCAL)
    locales["DER"] = derivada

    lado_izquierdo = _parsear_expresion_segura(
        izquierdo,
        locales,
    )

    lado_derecho = _parsear_expresion_segura(
        derecho,
        locales,
    )

    ecuacion = sp.Eq(
        lado_izquierdo - lado_derecho,
        0,
    )

    soluciones = sp.solve(
        ecuacion,
        derivada,
    )

    if not soluciones:
        raise ValueError(
            "No fue posible despejar la derivada dy/dx "
            "de la ecuación ingresada."
        )

    solucion = sp.simplify(soluciones[0])

    if solucion.has(derivada):
        raise ValueError(
            "No fue posible despejar completamente la derivada."
        )

    return solucion


# ============================================================
# 6. PARSEAR UNA EXPRESIÓN CON SYMPY
# ============================================================

def parsear_expresion(texto, locales_adicionales=None):
    """
    Convierte texto matemático en una expresión simbólica SymPy.
    """

    texto = normalizar_texto(texto)

    if not texto:
        raise ValueError(
            "La expresión matemática está vacía."
        )

    expresion = _parsear_expresion_segura(
        texto,
        locales_adicionales,
    )

    return sp.simplify(expresion)


# ============================================================
# 7. COMPROBAR SI UNA EXPRESIÓN ES SEPARABLE
# ============================================================

def es_separable(expresion):
    """
    Comprueba si el lado derecho de:

        dy/dx = F(x,y)

    puede expresarse como:

        f(x) * g(y)

    La expresión cero también se considera separable.
    """

    expresion = sp.simplify(expresion)

    if expresion == 0:
        return True

    try:
        separacion = sp.separatevars(
            expresion,
            symbols=[x, y],
            dict=True,
            force=True,
        )

    except Exception:
        return False

    if not isinstance(separacion, dict):
        return False

    parte_x = separacion.get(x, sp.Integer(1))
    parte_y = separacion.get(y, sp.Integer(1))

    coeficiente = separacion.get(
        "coeff",
        sp.Integer(1),
    )

    if parte_x.has(y):
        return False

    if parte_y.has(x):
        return False

    if coeficiente.has(x, y):
        return False

    reconstruida = sp.simplify(
        coeficiente * parte_x * parte_y
    )

    return sp.simplify(
        expresion - reconstruida
    ) == 0


# ============================================================
# 8. INTERPRETAR ECUACIONES CON DX Y DY
# ============================================================

def convertir_diferenciales_a_derivada(texto):
    """
    Convierte ecuaciones como:

        (1/y)dy = x dx

        y dy = x dx

        x dx + y dy = 0

        (x+1)dx + (y+1)dy = 0

    a la forma:

        dy/dx = F(x,y)
    """

    texto = normalizar_texto(texto)

    if "=" not in texto:
        raise ValueError(
            "La ecuación debe contener el signo =."
        )

    if texto.count("=") != 1:
        raise ValueError(
            "La ecuación contiene más de un signo =."
        )

    izquierda, derecha = texto.split("=", 1)

    izquierda = izquierda.strip()
    derecha = derecha.strip()

    if not izquierda or not derecha:
        raise ValueError(
            "Debes completar ambos lados de la ecuación."
        )

    # --------------------------------------------------------
    # REEMPLAZAR LOS DIFERENCIALES
    # --------------------------------------------------------

    def preparar_diferenciales(cadena):

        cadena = re.sub(
            r"\bdy\b",
            "DY",
            cadena,
            flags=re.IGNORECASE,
        )

        cadena = re.sub(
            r"\bdx\b",
            "DX",
            cadena,
            flags=re.IGNORECASE,
        )

        return cadena

    izquierda = preparar_diferenciales(izquierda)
    derecha = preparar_diferenciales(derecha)

    expr_izquierda = _parsear_expresion_segura(
        izquierda,
    )

    expr_derecha = _parsear_expresion_segura(
        derecha,
    )

    # Pasar todos los términos al lado izquierdo.
    expresion = sp.expand(
        expr_izquierda - expr_derecha
    )

    # --------------------------------------------------------
    # IDENTIFICAR M(x,y) Y N(x,y)
    # --------------------------------------------------------

    M_expr = sp.simplify(
        sp.diff(expresion, DX)
    )

    N_expr = sp.simplify(
        sp.diff(expresion, DY)
    )

    # Los coeficientes no deben contener diferenciales.
    if (
        M_expr.has(DX)
        or M_expr.has(DY)
        or N_expr.has(DX)
        or N_expr.has(DY)
    ):
        raise ValueError(
            "La ecuación diferencial contiene términos no lineales "
            "en dx o dy que este intérprete no reconoce."
        )

    # Comprobar que la ecuación sea realmente de la forma:
    # M(x,y)DX + N(x,y)DY = 0.
    residuo = sp.simplify(
        expresion
        - M_expr * DX
        - N_expr * DY
    )

    if residuo != 0:
        raise ValueError(
            "No se pudo identificar correctamente "
            "la forma M dx + N dy = 0."
        )

    if N_expr == 0:
        raise ValueError(
            "No se encontró un término asociado a dy. "
            "No se puede despejar dy/dx."
        )

    # --------------------------------------------------------
    # DESPEJAR LA DERIVADA
    # --------------------------------------------------------

    # M dx + N dy = 0
    # N dy = -M dx
    # dy/dx = -M/N

    lado_derecho = sp.simplify(
        -M_expr / N_expr
    )

    return lado_derecho


# ============================================================
# 9. INTERPRETAR ECUACIONES DE VARIABLES SEPARABLES
# ============================================================

def interpretar_separable(texto):
    """
    Acepta diferentes formas de escribir una ecuación separable.

    Ejemplos:

        dy/dx = 3*y

        y' = x*y

        dy/dx = x/y

        (1/y)dy = x dx

        x dx + y dy = 0
    """

    texto_original = texto

    texto = normalizar_texto(texto)

    if not texto:
        raise ValueError(
            "Debes ingresar una ecuación."
        )

    compacto = texto.replace(" ", "")

    # --------------------------------------------------------
    # CASO 1: y' = F(x,y)
    # --------------------------------------------------------

    if compacto.startswith("y'="):

        derecha = compacto.split("=", 1)[1]

        expresion = parsear_expresion(derecha)

    # --------------------------------------------------------
    # CASO 2: dy/dx = F(x,y)
    # --------------------------------------------------------

    elif re.match(
        r"^dy/dx=",
        compacto,
        flags=re.IGNORECASE,
    ):

        derecha = compacto.split("=", 1)[1]

        expresion = parsear_expresion(derecha)

    # --------------------------------------------------------
    # CASO 3: F(x,y) = dy/dx
    # --------------------------------------------------------

    elif re.search(
        r"=dy/dx$",
        compacto,
        flags=re.IGNORECASE,
    ):

        izquierda = compacto.rsplit("=", 1)[0]

        expresion = parsear_expresion(izquierda)

    # --------------------------------------------------------
    # CASO 4: ECUACIÓN ALGEBRAICA CON DERIVADA
    # --------------------------------------------------------

    elif (
        "dy/dx" in compacto.lower()
        or "y'" in compacto
    ):

        expresion = _resolver_derivada_despues_de_igualdad(
            texto
        )

    # --------------------------------------------------------
    # CASO 5: ECUACIONES CON DIFERENCIALES
    # --------------------------------------------------------

    elif (
        re.search(r"\bdx\b", texto, flags=re.IGNORECASE)
        or re.search(r"\bdy\b", texto, flags=re.IGNORECASE)
    ):

        expresion = convertir_diferenciales_a_derivada(
            texto
        )

    else:

        raise ValueError(
            "No se reconoció la forma de la ecuación diferencial."
        )

    expresion = sp.simplify(expresion)

    # --------------------------------------------------------
    # VALIDAR VARIABLES SEPARABLES
    # --------------------------------------------------------

    if not es_separable(expresion):

        raise ValueError(
            "La ecuación fue interpretada correctamente, "
            "pero no es de variables separables."
        )

    return {
        "texto_original": texto_original,
        "texto_normalizado": texto,
        "expresion": expresion,
        "forma_estandar": f"dy/dx = {sp.sstr(expresion)}",
    }


# ============================================================
# 10. OBTENER SOLAMENTE EL LADO DERECHO
# ============================================================

def obtener_lado_derecho(texto):
    """
    Devuelve únicamente F(x,y) de:

        dy/dx = F(x,y)
    """

    datos = interpretar_separable(texto)

    return datos["expresion"]


# ============================================================
# 11. INTERPRETAR DERIVADAS SIN EXIGIR SEPARABILIDAD
# ============================================================

def interpretar_derivada(texto):
    """
    Interpreta una ecuación diferencial de primer orden
    y devuelve su lado derecho F(x,y).

    A diferencia de interpretar_separable(), no exige
    que la ecuación sea separable.
    """

    texto_normalizado = normalizar_texto(texto)

    if not texto_normalizado:
        raise ValueError(
            "Debes ingresar una ecuación diferencial."
        )

    compacto = texto_normalizado.replace(" ", "")

    if compacto.startswith("y'="):
        expresion = parsear_expresion(
            compacto.split("=", 1)[1]
        )

    elif compacto.lower().startswith("dy/dx="):
        expresion = parsear_expresion(
            compacto.split("=", 1)[1]
        )

    elif compacto.lower().endswith("=dy/dx"):
        expresion = parsear_expresion(
            compacto.rsplit("=", 1)[0]
        )

    elif (
        "dy/dx" in compacto.lower()
        or "y'" in compacto
    ):
        expresion = _resolver_derivada_despues_de_igualdad(
            texto_normalizado
        )

    elif (
        re.search(r"\bdx\b", texto_normalizado, flags=re.IGNORECASE)
        or re.search(r"\bdy\b", texto_normalizado, flags=re.IGNORECASE)
    ):
        expresion = convertir_diferenciales_a_derivada(
            texto_normalizado
        )

    else:
        raise ValueError(
            "No se reconoció una derivada dy/dx."
        )

    return sp.simplify(expresion)


# ============================================================
# 12. CLASIFICAR ECUACIONES DIFERENCIALES
# ============================================================

def clasificar_ecuacion(texto):
    """
    Versión segura del clasificador: nunca lanza una excepción. Si la
    entrada no se puede analizar devuelve «Otro tipo / No identificado»
    con la explicación del problema.
    """
    try:
        return _clasificar_ecuacion(texto)
    except Exception as error:
        return {
            "tipo": "Otro tipo / No identificado",
            "explicacion": f"No se pudo analizar la ecuación: {error}",
            "confianza": 0.0,
            "expresion": None,
            "alternativas": [],
        }


def _clasificar_ecuacion(texto):
    """
    Clasifica ecuaciones diferenciales de primer orden
    que puedan ser verificadas por los módulos del proyecto.

    Categorías reconocidas:

    - Variables separables.
    - Ecuación lineal.
    - Ecuación exacta.
    - Ecuación no exacta.
    - Factor integrante en ecuaciones no exactas.
    - Otro tipo / No identificado.

    La clasificación se basa en verificaciones simbólicas,
    no únicamente en coincidencias de texto.
    """

    resultado = {
        "tipo": "Otro tipo / No identificado",
        "explicacion": (
            "No se pudo comprobar una forma compatible."
        ),
        "confianza": 0.0,
        "expresion": None,
        "alternativas": [],
    }

    if not isinstance(texto, str) or not texto.strip():
        return resultado

    texto_normalizado = normalizar_texto(texto)

    compacto = texto_normalizado.replace(" ", "")

    if not compacto:
        return resultado

    # --------------------------------------------------------
    # CASO 1: ECUACIONES CON DX Y DY
    # --------------------------------------------------------

    es_forma_diferencial = (
        (
            re.search(
                r"\bdx\b",
                texto_normalizado,
                flags=re.IGNORECASE,
            )
            or re.search(
                r"\bdy\b",
                texto_normalizado,
                flags=re.IGNORECASE,
            )
        )
        and "dy/dx" not in compacto.lower()
        and "y'" not in compacto
    )

    if es_forma_diferencial:

        try:
            from src.core.forma_diferencial import extraer_mn

            M_expr, N_expr = extraer_mn(
                texto_normalizado
            )

        except Exception:
            return resultado

        My = sp.simplify(
            sp.diff(M_expr, y)
        )

        Nx = sp.simplify(
            sp.diff(N_expr, x)
        )

        diferencia = sp.simplify(
            My - Nx
        )

        if diferencia == 0:

            resultado.update({
                "tipo": "Ecuacion exacta",
                "explicacion": (
                    "En la forma M(x,y)dx + N(x,y)dy = 0, "
                    "∂M/∂y = ∂N/∂x."
                ),
                "confianza": 1.0,
            })

            return resultado

        # Comprobar si existe un factor integrante conocido.
        try:
            from src.metodos.no_exactas import resolver_no_exacta

            datos = resolver_no_exacta(
                texto_normalizado
            )

        except Exception:
            datos = None

        if (
            datos
            and datos.get("factor_integrante") is not None
        ):

            resultado.update({
                "tipo": "Factor integrante en ecuaciones no exactas",
                "explicacion": (
                    "La ecuación no es exacta porque "
                    "∂M/∂y ≠ ∂N/∂x. "
                    f"Se encontró el factor "
                    f"{sp.sstr(datos['factor_integrante'])} "
                    f"de tipo {datos.get('tipo_factor', 'no especificado')}."
                ),
                "confianza": 0.95,
                "factor_integrante": datos["factor_integrante"],
            })

        else:

            resultado.update({
                "tipo": "Ecuacion no exacta",
                "explicacion": (
                    "La ecuación no es exacta porque "
                    "∂M/∂y ≠ ∂N/∂x. "
                    "No se encontró un factor integrante que dependa "
                    "únicamente de x o únicamente de y."
                ),
                "confianza": 0.95,
            })

        return resultado

    # --------------------------------------------------------
    # CASO 2: ECUACIONES ESCRITAS COMO dy/dx = F(x,y)
    # --------------------------------------------------------

    try:
        expresion = interpretar_derivada(
            texto_normalizado
        )

    except Exception:
        return resultado

    resultado["expresion"] = expresion

    # --------------------------------------------------------
    # CASO 3: VARIABLES SEPARABLES
    # --------------------------------------------------------

    if es_separable(expresion):

        explicacion = (
            "El lado derecho se puede expresar como f(x)g(y), "
            "por lo que las variables pueden separarse "
            "e integrarse por separado."
        )

        alternativas = []

        try:
            from src.metodos.lineales import resolver_lineal

            datos_lineales = resolver_lineal(
                texto_normalizado
            )

        except Exception:
            datos_lineales = None

        if (
            datos_lineales
            and datos_lineales.get("factor_integrante") is not None
        ):

            alternativas.append(
                "También es lineal y puede resolverse con factor "
                "integrante μ(x) = "
                f"{sp.sstr(datos_lineales['factor_integrante'])}. "
                "Se priorizaron variables separables porque "
                "la expresión permite separar e integrar directamente."
            )

        resultado.update({
            "tipo": "Variables separables",
            "explicacion": explicacion,
            "confianza": 1.0,
            "metodo_aplicado": "Variables separables",
            "alternativas": alternativas,
        })

        return resultado

    # --------------------------------------------------------
    # CASO 4: ECUACIONES LINEALES
    # --------------------------------------------------------

    try:
        from src.metodos.lineales import resolver_lineal

        datos_lineales = resolver_lineal(
            texto_normalizado
        )

    except Exception:
        return resultado

    resultado.update({
        "tipo": "Ecuacion lineal",
        "explicacion": (
            "La ecuación se reduce a y' + P(x)y = Q(x). "
            "La solución se calcula mediante el factor integrante "
            f"μ(x) = {sp.sstr(datos_lineales['factor_integrante'])}."
        ),
        "confianza": 0.95,
        "metodo_aplicado": "Factor integrante",
        "factor_integrante": datos_lineales["factor_integrante"],
        "alternativas": [],
    })

    return resultado
