"""
Interfaz del método de variables separables.

La lógica matemática está en src/metodos/variables_separables.py.
La función interpretar_solucion es lógica pura (sin Streamlit) y se
prueba por separado.
"""

import numpy as np
import sympy as sp
import streamlit as st

from src.core.parser import x, y
from src.metodos.variables_separables import resolver_separable
from src.ui.componentes import mostrar_caja_interpretacion, mostrar_grafica
from src.ui.contenido_metodos import SEPARABLES
from src.ui.didactica import (
    mostrar_guia_metodo,
    titulo_seccion,
)
from src.ui.ejemplos_metodos import mostrar_ejemplo_separable, tabla_de_valores
from src.ui.ejercicios import mostrar_ejercicio_opcion_multiple
from src.ui.graficas import (
    crear_campo_escalar,
    crear_campo_pendientes,
    crear_grafica_familia,
    crear_grafica_solucion,
)
from src.ui.pizarra import mostrar_pizarra_matematica


# ============================================================
# TIPOS DE ECUACIONES DE VARIABLES SEPARABLES
# ============================================================

TIPOS_SEPARABLES = {
    "1. Producto f(x)·g(y)": {
        "forma": r"\frac{dy}{dx}=f(x)\,g(y)",
        "separacion": r"\frac{dy}{g(y)}=f(x)\,dx",
        "descripcion": "Es la forma general. La derivada es el producto de "
                       "una función de x por una función de y.",
        "ejemplo": "dy/dx = x*y",
        "ejemplo_latex": r"\frac{dy}{dx}=xy\;\Rightarrow\;\frac{dy}{y}=x\,dx",
    },
    "2. Cociente f(x)/h(y)": {
        "forma": r"\frac{dy}{dx}=\frac{f(x)}{h(y)}",
        "separacion": r"h(y)\,dy=f(x)\,dx",
        "descripcion": "La función de y está en el denominador; basta con "
                       "multiplicar en cruz.",
        "ejemplo": "dy/dx = x/y",
        "ejemplo_latex": r"\frac{dy}{dx}=\frac{x}{y}\;\Rightarrow\;y\,dy=x\,dx",
    },
    "3. Solo depende de x": {
        "forma": r"\frac{dy}{dx}=f(x)",
        "separacion": r"dy=f(x)\,dx\;\Rightarrow\;y=\int f(x)\,dx+C",
        "descripcion": "Caso más simple (g(y) = 1): la solución es una "
                       "integral directa.",
        "ejemplo": "dy/dx = 3*x^2",
        "ejemplo_latex": r"\frac{dy}{dx}=3x^2\;\Rightarrow\;y=x^3+C",
    },
    "4. Autónoma: solo depende de y": {
        "forma": r"\frac{dy}{dx}=g(y)",
        "separacion": r"\frac{dy}{g(y)}=dx",
        "descripcion": "La pendiente no depende de x (f(x) = 1). Aquí están "
                       "el crecimiento exponencial y el logístico; las raíces "
                       "de g(y) son equilibrios.",
        "ejemplo": "dy/dx = y*(1-y)",
        "ejemplo_latex": r"\frac{dy}{dx}=y(1-y)\;\Rightarrow\;"
                         r"\frac{dy}{y(1-y)}=dx",
    },
    "5. Forma diferencial M(x)dx + N(y)dy = 0": {
        "forma": r"M(x)\,dx+N(y)\,dy=0",
        "separacion": r"\int M(x)\,dx+\int N(y)\,dy=C",
        "descripcion": "Cada diferencial ya está acompañado solo por su "
                       "variable: se integra cada término directamente.",
        "ejemplo": "x dx + y dy = 0",
        "ejemplo_latex": r"x\,dx+y\,dy=0\;\Rightarrow\;x^2+y^2=C",
    },
    "6. Exponencial de una suma": {
        "forma": r"\frac{dy}{dx}=e^{\,f(x)+g(y)}",
        "separacion": r"e^{-g(y)}\,dy=e^{f(x)}\,dx",
        "descripcion": "Parece no separable, pero por la ley de los "
                       "exponentes e^(a+b) = e^a·e^b sí lo es.",
        "ejemplo": "dy/dx = e^(x+y)",
        "ejemplo_latex": r"\frac{dy}{dx}=e^{x+y}=e^xe^y\;\Rightarrow\;"
                         r"e^{-y}\,dy=e^x\,dx",
    },
    "7. Lineal homogénea": {
        "forma": r"\frac{dy}{dx}=p(x)\,y",
        "separacion": r"\frac{dy}{y}=p(x)\,dx\;\Rightarrow\;y=Ce^{\int p(x)dx}",
        "descripcion": "Una ecuación lineal sin término independiente "
                       "también es separable.",
        "ejemplo": "dy/dx = 2*x*y",
        "ejemplo_latex": r"\frac{dy}{dx}=2xy\;\Rightarrow\;y=Ce^{x^2}",
    },
}


# ============================================================
# LÓGICA: INTERPRETACIÓN DE LA SOLUCIÓN
# ============================================================

def _valores_reales(expresion, xs):
    """Evalúa una expresión de x y devuelve solo los valores reales y finitos."""
    funcion = sp.lambdify(x, expresion, "numpy")

    with np.errstate(all="ignore"):
        try:
            ys = np.asarray(funcion(xs), dtype=complex) * np.ones_like(xs)
        except Exception:
            return np.array([]), np.array([])

    validos = np.isfinite(ys) & (np.abs(ys.imag) < 1e-9)
    return xs[validos], ys.real[validos]


def _formato(valor):
    valor = float(valor)
    if abs(valor - round(valor)) < 1e-9:
        return str(int(round(valor)))
    return f"{valor:.4g}"


def interpretar_solucion(resultado, intervalo=(-5, 5)):
    """
    Construye la interpretación de la gráfica a partir de la solución
    calculada: punto inicial, pendiente, crecimiento, extremos,
    dominio, equilibrios y familia de soluciones.
    """
    lineas = []
    expresion = resultado["expresion"]
    particular = resultado.get("solucion_particular")
    constantes = resultado.get("soluciones_constantes_verificadas") or []
    f_x = sp.simplify(resultado["coeficiente"] * resultado["parte_x"])

    if particular is not None:
        rhs = particular.rhs
        x0 = resultado["condicion"]["x0"]
        y0 = resultado["condicion"]["y0"]

        lineas.append(
            f"La curva es la solución particular y = {sp.sstr(rhs)}: es la "
            f"única de la familia que pasa por el punto inicial "
            f"({_formato(x0)}, {_formato(y0)}), marcado en la gráfica."
        )

        try:
            pendiente = float(expresion.subs({x: x0, y: y0}))
            if abs(pendiente) < 1e-12:
                tendencia = "la curva es horizontal en ese punto"
            elif pendiente > 0:
                tendencia = "la curva va subiendo en ese punto"
            else:
                tendencia = "la curva va bajando en ese punto"
            lineas.append(
                f"La pendiente en el punto inicial es dy/dx = "
                f"{_formato(pendiente)}: {tendencia}."
            )
        except (TypeError, ValueError):
            pass

        xs = np.linspace(intervalo[0], intervalo[1], 801)
        xs_validos, ys = _valores_reales(rhs, xs)

        if xs_validos.size > 2:
            if xs_validos.size < xs.size * 0.98:
                lineas.append(
                    f"La solución solo es real entre x ≈ "
                    f"{_formato(xs_validos.min())} y x ≈ "
                    f"{_formato(xs_validos.max())} dentro de "
                    f"[{intervalo[0]}, {intervalo[1]}]: fuera de esa zona "
                    "aparece una raíz de un número negativo, un logaritmo "
                    "no definido o una asíntota."
                )

            diferencias = np.diff(ys)
            if np.all(diferencias >= -1e-12):
                lineas.append(
                    "En todo el intervalo dibujado la solución es creciente."
                )
            elif np.all(diferencias <= 1e-12):
                lineas.append(
                    "En todo el intervalo dibujado la solución es decreciente."
                )
            else:
                signos = np.sign(diferencias)
                cambios = np.where(np.diff(signos) != 0)[0]
                for indice in cambios[:3]:
                    tipo = "mínimo" if signos[indice] < 0 else "máximo"
                    lineas.append(
                        f"La curva tiene un {tipo} cerca de x ≈ "
                        f"{_formato(xs_validos[indice + 1])}, donde la "
                        f"pendiente cambia de signo (y ≈ "
                        f"{_formato(ys[indice + 1])})."
                    )

            lineas.append(
                f"En el intervalo dibujado, y toma valores entre "
                f"{_formato(ys.min())} y {_formato(ys.max())}."
            )

        if len(resultado.get("soluciones_generales", [])) > 1:
            lineas.append(
                "La solución general tiene varias ramas (por ejemplo ±); la "
                "condición inicial determinó cuál se dibuja."
            )

    else:
        lineas.append(
            "Como no hay condición inicial, se dibuja la familia de "
            "soluciones: cada curva corresponde a un valor distinto de la "
            "constante C."
        )
        lineas.append(
            "Todas las curvas siguen la misma ley dy/dx = "
            f"{sp.sstr(expresion)}; la constante solo las desplaza o las "
            "escala."
        )
        lineas.append(
            "Para obtener una sola curva, activa la condición inicial "
            "y(x₀) = y₀ y vuelve a resolver."
        )

    if constantes:
        valores = ", ".join(f"y = {sp.sstr(c)}" for c in constantes)
        lineas.append(
            f"Las rectas horizontales {valores} son soluciones constantes "
            "(equilibrios): allí g(y) = 0 y la pendiente es cero, así que "
            "una solución que empieza en ese valor se queda ahí."
        )

    try:
        raices_x = [
            r for r in sp.solve(f_x, x) if r.is_real
        ] if f_x.has(x) else []
    except (NotImplementedError, TypeError):
        raices_x = []

    if raices_x:
        valores = ", ".join(f"x = {sp.sstr(r)}" for r in raices_x[:4])
        lineas.append(
            f"En {valores} se anula f(x), por lo que todas las soluciones "
            "tienen pendiente cero ahí: son candidatos a máximos o mínimos."
        )

    return lineas


# ============================================================
# INTERFAZ
# ============================================================

SIN_TIPO = "— Selecciona un tipo de ecuación —"


def _mostrar_tipos():
    tipo = st.selectbox(
        "Tipos de ecuaciones con variables separables",
        [SIN_TIPO, *TIPOS_SEPARABLES],
        key="separable_tipo",
    )

    if tipo == SIN_TIPO:
        return

    datos = TIPOS_SEPARABLES[tipo]

    with st.container(border=True):
        st.markdown(f"**{tipo}**")
        st.write(datos["descripcion"])
        col_forma, col_separacion = st.columns(2)
        with col_forma:
            st.markdown("**Forma**")
            st.latex(datos["forma"])
        with col_separacion:
            st.markdown("**Separación**")
            st.latex(datos["separacion"])

        st.markdown("**Ejemplo resuelto paso a paso**")
        st.code(datos["ejemplo"], language="text")
        st.caption("Puedes copiar este ejemplo y pegarlo en la pizarra.")

        try:
            resultado = resolver_separable(datos["ejemplo"], False, 0, 1)
        except Exception as error:
            st.warning(f"No fue posible resolver el ejemplo: {error}")
            return

        _mostrar_procedimiento(resultado, datos["ejemplo"])


def _mostrar_procedimiento(resultado, texto):
    expresion = resultado["expresion"]
    f_x = sp.simplify(resultado["coeficiente"] * resultado["parte_x"])
    g_y = resultado["parte_y"]

    st.markdown("#### Paso 1. Ecuación ingresada")
    st.write("Esta es la ecuación que escribiste:")
    st.code(texto, language="text")
    st.write("El programa la interpreta así:")
    st.latex(r"\frac{dy}{dx}=" + sp.latex(expresion))

    st.markdown("#### Paso 2. Identificar f(x) y g(y)")
    st.write(
        "Se factoriza el lado derecho como el producto de una función que "
        "solo depende de x y otra que solo depende de y. Si no se pudiera "
        "factorizar así, la ecuación no sería separable."
    )
    st.latex(
        r"f(x)=" + sp.latex(f_x) + r",\qquad g(y)=" + sp.latex(g_y)
    )

    st.markdown("#### Paso 3. Buscar soluciones constantes")
    constantes = resultado["soluciones_constantes_verificadas"]
    if constantes:
        st.write(
            "Antes de dividir entre g(y) se resuelve g(y) = 0. Cada raíz es "
            "una solución constante que se perdería al dividir:"
        )
        st.latex(
            r",\;".join("y=" + sp.latex(c) for c in constantes)
        )
    else:
        st.write(
            "Se resuelve g(y) = 0. No hay valores reales que lo cumplan, así "
            "que no hay soluciones constantes y se puede dividir sin perder "
            "soluciones."
        )

    st.markdown("#### Paso 4. Separar las variables")
    st.write(
        "Se divide entre g(y) y se multiplica por dx: todo lo que tiene y "
        "queda con dy y todo lo que tiene x queda con dx."
    )
    st.latex(
        sp.latex(resultado["lado_y"]) + r"\,dy="
        + sp.latex(resultado["lado_x"]) + r"\,dx"
    )

    st.markdown("#### Paso 5. Integrar ambos lados")
    st.write(
        "Se integra el lado izquierdo respecto de y y el derecho respecto "
        "de x:"
    )
    st.latex(
        r"\int " + sp.latex(resultado["lado_y"]) + r"\,dy=\int "
        + sp.latex(resultado["lado_x"]) + r"\,dx"
    )
    st.latex(
        sp.latex(resultado["integral_y"]) + "="
        + sp.latex(resultado["integral_x"]) + "+C"
    )
    if resultado["integral_y"].has(sp.Abs) or resultado["integral_x"].has(sp.Abs):
        st.caption(
            "Aparece ln|·| porque la antiderivada de 1/u es ln|u|, válida "
            "también cuando u es negativa."
        )
    st.write(
        "Las dos constantes de integración se reúnen en una sola, C."
    )

    st.markdown("#### Paso 6. Solución general")
    ramas = resultado.get(
        "soluciones_generales", [resultado["solucion_general"]]
    )
    st.write(
        "Se despeja y. La constante C₁ representa cualquier valor: por eso "
        "el resultado es una familia de soluciones."
    )
    if len(ramas) > 1:
        st.caption(
            "Al despejar aparecen varias ramas (por ejemplo ±). Todas son "
            "soluciones; la condición inicial decide cuál se usa."
        )
    for rama in ramas:
        st.latex(sp.latex(rama))

    if resultado["usar_condicion"]:
        condicion = resultado["condicion"]

        st.markdown("#### Paso 7. Aplicar la condición inicial")
        st.write(
            f"Se sustituyen x = {condicion['x0']} e y = {condicion['y0']} "
            "y se despeja la constante:"
        )
        st.latex(sp.latex(condicion["ecuacion_constante"]))
        st.latex(r"C=" + sp.latex(condicion["valor_c"]))

        st.markdown("#### Paso 8. Solución particular")
        st.write("Se reemplaza el valor de la constante en la solución general:")
        st.latex(sp.latex(resultado["solucion_particular"]))

    numero = 9 if resultado["usar_condicion"] else 7
    st.markdown(f"#### Paso {numero}. Verificación")
    solucion = (
        resultado["solucion_particular"]
        if resultado["solucion_particular"] is not None
        else ramas[0]
    )

    if isinstance(solucion, sp.Equality) and solucion.lhs == sp.Function("y")(x):
        # La derivada de |u| es sign(u); se escribe sign(u) = |u|/u para
        # que, por ejemplo, (x·|x|/2)' se muestre como |x| y no por casos.
        derivada = sp.simplify(
            sp.diff(solucion.rhs, x).replace(sp.sign, lambda u: sp.Abs(u) / u)
        )
        sustituida = sp.simplify(expresion.subs(y, solucion.rhs))
        st.write(
            "Se deriva la solución y se compara con el lado derecho de la "
            "ecuación evaluado en la solución; si coinciden, la solución es "
            "correcta."
        )
        st.latex(r"y'=" + sp.latex(derivada))
        st.latex(r"f(x)\,g(y)=" + sp.latex(sustituida))
        st.latex(
            r"y'-f(x)\,g(y)=" + sp.latex(sp.simplify(derivada - sustituida))
        )

    if resultado["verificada"]:
        st.success("La solución satisface la ecuación diferencial.")
    else:
        st.warning(
            "No se pudo confirmar la solución mediante la verificación "
            "simbólica."
        )


def _mostrar_graficas(resultado):
    punto_inicial = None

    if resultado["usar_condicion"]:
        punto_inicial = (
            float(resultado["condicion"]["x0"]),
            float(resultado["condicion"]["y0"]),
        )

    tab_solucion, tab_pendientes, tab_escalar = st.tabs([
        "Curva solución",
        "Campo de pendientes",
        "Campo escalar e isoclinas",
    ])

    with tab_solucion:
        if resultado["solucion_particular"] is not None:
            figura_solucion = crear_grafica_solucion(
                resultado["solucion_particular"],
                inicio=-5,
                fin=5,
                punto_inicial=punto_inicial,
            )
        else:
            figura_solucion = crear_grafica_familia(
                resultado["solucion_general"],
                inicio=-5,
                fin=5,
            )

        mostrar_grafica(
            figura_solucion,
            interpretar_solucion(resultado),
            key="separable_grafica_solucion",
        )

    with tab_pendientes:
        figura_pendientes = crear_campo_pendientes(
            resultado["expresion"],
            resultado["solucion_particular"],
            punto_inicial=punto_inicial,
            x_min=-5,
            x_max=5,
            y_min=-5,
            y_max=5,
        )

        mostrar_grafica(
            figura_pendientes,
            [
                "Cada flecha indica la pendiente dy/dx = "
                f"{sp.sstr(resultado['expresion'])} en ese punto del plano.",
                "Una solución es una curva que en cada punto sigue la "
                "dirección de las flechas.",
                "Donde las flechas son horizontales la pendiente es cero; "
                "donde son casi verticales la solución cambia muy rápido.",
            ],
            key="separable_campo_pendientes",
        )

    with tab_escalar:
        figura_escalar = crear_campo_escalar(
            resultado["expresion"],
            x_min=-5,
            x_max=5,
            y_min=-5,
            y_max=5,
        )

        mostrar_grafica(
            figura_escalar,
            [
                "Los colores indican el valor de la pendiente en cada punto: "
                "cuanto más intenso, más empinada es la solución allí.",
                "Las curvas de nivel son las isoclinas: puntos donde todas "
                "las soluciones tienen la misma pendiente.",
                "La isoclina de pendiente 0 separa las zonas donde las "
                "soluciones suben de las zonas donde bajan.",
            ],
            key="separable_campo_escalar",
        )


def render_ecuaciones_separables():
    st.title("Ecuaciones de variables separables")

    mostrar_guia_metodo(SEPARABLES)

    # ----------------------------------------------------------
    # EJEMPLO RESUELTO (calculado con el motor)
    # ----------------------------------------------------------

    titulo_seccion("D")

    mostrar_ejemplo_separable(
        "dy/dx = x*y",
        0,
        1,
        r"\frac{dy}{dx}=xy,\qquad y(0)=1",
    )

    # ----------------------------------------------------------
    # PRÁCTICA
    # ----------------------------------------------------------

    titulo_seccion("E")

    mostrar_ejercicio_opcion_multiple(
        "separables_ejercicio_1",
        "¿Cuál de estas ecuaciones es de variables separables?",
        ["y' = x + y", "y' = x·e^y", "y' = sin(xy)"],
        "y' = x·e^y",
        "x·e^y es el producto de f(x) = x por g(y) = e^y. "
        "En x + y y en sin(xy) las variables no se pueden separar.",
    )

    mostrar_ejercicio_opcion_multiple(
        "separables_ejercicio_2",
        "Al integrar dy/y, ¿qué se obtiene?",
        ["ln(y) + C", "ln|y| + C", "1/y² + C"],
        "ln|y| + C",
        "La antiderivada de 1/y es ln|y|: el valor absoluto hace que "
        "la fórmula sea válida también para y < 0.",
    )

    # ----------------------------------------------------------
    # PIZARRA MATEMÁTICA
    # ----------------------------------------------------------

    st.divider()
    titulo_seccion("F")

    st.markdown(
        "Escribe aquí **cualquier ecuación de variables separables** o "
        "cópiala del navegador y pégala con **Ctrl + V**. El programa "
        "identificará f(x) y g(y), separará las variables, integrará y te "
        "mostrará el procedimiento completo con su gráfica."
    )
    st.caption(
        "Formatos válidos: dy/dx = x*y  ·  y' = x/y  ·  x dx + y dy = 0. "
        "Usa las variables x e y y escribe * entre letras (x*y)."
    )

    texto = mostrar_pizarra_matematica(
        clave_estado="ecuacion_separable",
        prefijo="separable",
        modulo="separables",
        incluir_teclado=True,
        ejemplos=None,
        instrucciones=(
            "Escribe o pega tu ecuación de variables separables."
        ),
        # Orden: campo → tipos de ecuaciones → teclado → vista previa.
        contenido_bajo_campo=_mostrar_tipos,
    )

    st.subheader("Condición inicial (opcional)")

    usar_condicion = st.checkbox(
        "Aplicar condición inicial y(x₀) = y₀",
        key="separable_usar_condicion",
    )

    col1, col2 = st.columns(2)

    with col1:
        x0 = st.number_input(
            "Valor de x₀",
            value=0.0,
            step=0.1,
            key="separable_x0",
            disabled=not usar_condicion,
        )

    with col2:
        y0 = st.number_input(
            "Valor de y₀",
            value=1.0,
            step=0.1,
            key="separable_y0",
            disabled=not usar_condicion,
        )

    entrada_actual = (
        texto.strip(),
        bool(usar_condicion),
        float(x0),
        float(y0),
    )

    if st.button(
        "RESOLVER ECUACIÓN",
        type="primary",
        key="separable_resolver",
        width="stretch",
    ):
        if not texto.strip():
            st.warning("Primero debes escribir una ecuación.")

            st.session_state["separable_resultado"] = None
            st.session_state["separable_entrada_resuelta"] = None

        else:
            try:
                resultado = resolver_separable(
                    texto.strip(),
                    bool(usar_condicion),
                    float(x0),
                    float(y0),
                )

                st.session_state["separable_resultado"] = resultado
                st.session_state["separable_entrada_resuelta"] = (
                    entrada_actual
                )

            except Exception as error:
                st.session_state["separable_resultado"] = None
                st.session_state["separable_entrada_resuelta"] = None

                st.error("No fue posible resolver la ecuación.")
                st.caption(str(error))

    resultado = st.session_state.get("separable_resultado")

    entrada_resuelta = st.session_state.get(
        "separable_entrada_resuelta"
    )

    if resultado is not None and entrada_resuelta != entrada_actual:
        resultado = None
        st.session_state["separable_resultado"] = None
        st.session_state["separable_entrada_resuelta"] = None

    if resultado is None:
        return

    # ----------------------------------------------------------
    # RESULTADOS
    # ----------------------------------------------------------

    st.divider()
    titulo_seccion("G", "procedimiento de solución")

    _mostrar_procedimiento(resultado, texto.strip())

    if resultado["solucion_particular"] is not None:
        st.markdown("#### Tabla de valores (calculada con NumPy)")

        x_inicial = float(resultado["condicion"]["x0"])

        try:
            st.dataframe(
                tabla_de_valores(
                    resultado["solucion_particular"],
                    x_inicial - 2,
                    x_inicial + 2,
                ).round(4),
                hide_index=True,
                width="stretch",
            )
        except Exception as error:
            st.info(
                "No fue posible evaluar la solución en todo el intervalo "
                f"[x₀ − 2, x₀ + 2]: {error}"
            )

    st.divider()
    st.subheader("Representación gráfica")

    _mostrar_graficas(resultado)
