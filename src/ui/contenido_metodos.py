"""
Contenido didáctico de cada método: qué es, cómo funciona, para qué
sirve en la vida real y formulario.

Solo contiene textos y fórmulas en LaTeX; no realiza cálculos.
Los ejemplos resueltos se calculan con los motores de src/metodos/.
"""


SEPARABLES = {
    "que_es": [
        "Una ecuación diferencial de variables separables es una ecuación de "
        "primer orden en la que la derivada dy/dx se puede escribir como el "
        "producto de dos factores: uno que depende solo de la variable "
        "independiente x y otro que depende solo de la función y.",
        "Su nombre viene de la idea central del método: las dos variables se "
        "pueden «separar», dejando todo lo que tiene y junto a dy en un lado "
        "de la igualdad y todo lo que tiene x junto a dx en el otro. Es el "
        "primer método que se estudia porque solo requiere saber integrar.",
    ],
    "explicacion": [
        "El método transforma una ecuación diferencial en dos integrales "
        "comunes. Si dy/dx = f(x)·g(y), se divide entre g(y) y se multiplica "
        "por dx; así cada lado contiene una sola variable. Después se integra "
        "cada lado por separado: el izquierdo respecto de y y el derecho "
        "respecto de x.",
        "Al integrar aparece una constante C. Esa constante hace que el "
        "resultado no sea una sola función sino una familia de curvas: la "
        "solución general. Si además se conoce un punto de la curva, la "
        "condición inicial y(x₀) = y₀, se calcula C y se obtiene la solución "
        "particular.",
        "Hay que cuidar un detalle: al dividir entre g(y) se pierden los "
        "valores donde g(y) = 0. Esos valores son soluciones constantes "
        "(rectas horizontales) y se revisan por separado.",
    ],
    "condiciones": [
        "La ecuación es de primer orden.",
        "El lado derecho se puede factorizar como f(x)·g(y).",
        "Para dividir entre g(y) se necesita g(y) ≠ 0; las raíces de g(y) "
        "dan soluciones constantes.",
    ],
    "pasos": [
        "Escribir la ecuación como dy/dx = f(x)·g(y) e identificar f(x) y g(y).",
        "Buscar las soluciones constantes resolviendo g(y) = 0.",
        "Separar las variables: dy/g(y) = f(x) dx.",
        "Integrar ambos lados y agregar una sola constante C.",
        "Despejar y, si es posible, para obtener la solución general.",
        "Aplicar la condición inicial y(x₀) = y₀ para calcular C.",
        "Verificar derivando la solución y sustituyendo en la ecuación.",
    ],
    "ejemplos_si": [
        r"y'=xy",
        r"y'=\frac{x}{y}",
        r"y'=e^{x}\cos^2 y",
        r"y'=3y",
    ],
    "ejemplos_no": [
        (r"y'=x+y", "x + y no se puede escribir como f(x)·g(y)."),
        (r"y'=\sin(xy)", "x e y aparecen mezclados dentro del seno."),
    ],
    "aplicaciones": [
        {
            "titulo": "Crecimiento de poblaciones",
            "latex": r"\frac{dP}{dt}=kP\;\Rightarrow\;P(t)=P_0e^{kt}",
            "texto": "Si una población tiene recursos ilimitados, crece a una "
                     "tasa proporcional a su tamaño. Separando variables se "
                     "obtiene el crecimiento exponencial; así se estima, por "
                     "ejemplo, cuántas bacterias habrá en un cultivo después "
                     "de cierto tiempo.",
        },
        {
            "titulo": "Desintegración radiactiva y datación con carbono 14",
            "latex": r"\frac{dN}{dt}=-\lambda N\;\Rightarrow\;N(t)=N_0e^{-\lambda t}",
            "texto": "La cantidad de material radiactivo disminuye a una tasa "
                     "proporcional a la cantidad presente. Con esta solución "
                     "se calcula la vida media y la edad de fósiles y restos "
                     "arqueológicos.",
        },
        {
            "titulo": "Ley de enfriamiento de Newton",
            "latex": r"\frac{dT}{dt}=-k\,(T-T_a)",
            "texto": "Un objeto se enfría (o calienta) a una tasa proporcional "
                     "a la diferencia con la temperatura ambiente Tₐ. Se usa "
                     "en medicina forense para estimar la hora de un "
                     "fallecimiento y en la industria de alimentos.",
        },
        {
            "titulo": "Crecimiento logístico",
            "latex": r"\frac{dP}{dt}=rP\left(1-\frac{P}{K}\right)",
            "texto": "Cuando los recursos son limitados, la población se "
                     "estabiliza en la capacidad de carga K. Modela la "
                     "propagación de una epidemia, la adopción de una "
                     "tecnología o la población de una especie en un "
                     "ecosistema.",
        },
        {
            "titulo": "Eliminación de un medicamento",
            "latex": r"\frac{dC}{dt}=-kC",
            "texto": "La concentración de muchos fármacos en la sangre baja de "
                     "forma proporcional a la concentración. Sirve para "
                     "decidir cada cuántas horas se debe tomar una dosis.",
        },
    ],
    "formulario_intro": (
        "Las tres fórmulas del método, en el orden en que se aplican:"
    ),
    "formulas": [
        {
            "nombre": "1. Forma general",
            "latex": r"\frac{dy}{dx}=f(x)\,g(y)",
            "explicacion": "La derivada se escribe como el producto de una "
                           "función de x por una función de y.",
            "simbolos": {
                "x": "Variable independiente.",
                "y": "Variable dependiente (la función buscada).",
                "dy/dx": "Derivada de y respecto de x.",
                "f(x)": "Factor que depende únicamente de x.",
                "g(y)": "Factor que depende únicamente de y.",
            },
            "cuando": "Para reconocer si una ecuación es separable.",
            "como": "Factorizar el lado derecho; si queda un producto de "
                    "una función de x por una de y, es separable.",
        },
        {
            "nombre": "2. Separación de variables",
            "latex": r"\frac{dy}{g(y)}=f(x)\,dx",
            "explicacion": "Se reúnen los términos con y junto a dy y los "
                           "términos con x junto a dx.",
            "simbolos": {
                "dy, dx": "Diferenciales de y y de x.",
                "1/g(y)": "Factor que queda del lado de y.",
            },
            "cuando": "Después de identificar f(x) y g(y), con g(y) ≠ 0.",
            "como": "Dividir ambos lados entre g(y) y multiplicar por dx.",
        },
        {
            "nombre": "3. Integración de ambos lados",
            "latex": r"\int\frac{dy}{g(y)}=\int f(x)\,dx+C",
            "explicacion": "Cada lado se integra respecto de su propia "
                           "variable. El resultado es la solución general.",
            "simbolos": {
                "∫": "Integral indefinida.",
                "C": "Constante de integración (una sola, reúne las dos).",
            },
            "cuando": "Una vez separadas las variables.",
            "como": "Integrar el lado izquierdo respecto de y y el derecho "
                    "respecto de x. Si aparece ∫dy/y, el resultado es ln|y|. "
                    "Con y(x₀) = y₀ se calcula C.",
        },
    ],
}


LINEALES = {
    "que_es": [
        "Una ecuación diferencial lineal de primer orden es aquella en la que "
        "la función desconocida y y su derivada y' aparecen solo con "
        "exponente 1: no se elevan a potencias, no se multiplican entre sí y "
        "no están dentro de funciones como seno, exponencial o logaritmo. "
        "Los coeficientes que las acompañan pueden depender de x.",
        "Es una de las familias de ecuaciones más importantes porque siempre "
        "tiene un procedimiento de solución: el método del factor integrante.",
    ],
    "explicacion": [
        "Lo primero es escribir la ecuación en su forma estándar, con "
        "coeficiente 1 en y'. En esa forma se reconocen dos funciones: P(x), "
        "que multiplica a y, y Q(x), el término que no contiene a y.",
        "El lado izquierdo, y' + P(x)y, no se puede integrar directamente. "
        "La idea es multiplicar toda la ecuación por una función μ(x), el "
        "factor integrante, elegida de modo que el lado izquierdo se "
        "convierta en la derivada de un producto: (μ·y)'. Entonces basta con "
        "integrar una vez y despejar y.",
        "Si Q(x) = 0 la ecuación se llama homogénea y también puede "
        "resolverse por variables separables.",
    ],
    "condiciones": [
        "La ecuación es de primer orden.",
        "y e y' aparecen elevadas a la primera potencia.",
        "No aparecen productos como y·y' ni funciones como sin(y) o e^y.",
        "Los coeficientes P(x) y Q(x) dependen únicamente de x.",
    ],
    "pasos": [
        "Escribir la ecuación en forma estándar: dividir entre el "
        "coeficiente de y' para que quede y' + P(x)y = Q(x).",
        "Identificar P(x), el coeficiente de y.",
        "Identificar Q(x), el término independiente.",
        "Calcular el factor integrante μ(x) = e^(∫P(x)dx).",
        "Multiplicar, integrar y despejar y.",
        "Aplicar la condición inicial, si existe.",
        "Verificar sustituyendo la solución en la ecuación original.",
    ],
    "ejemplos_si": [
        r"y'+2y=x",
        r"y'+xy=x^2",
        r"y'+\frac{1}{x}y=x",
        r"y'-2y=\sin x",
    ],
    "ejemplos_no": [
        (r"y'+y^2=x", "y aparece al cuadrado."),
        (r"y'+y\,y'=x", "aparece el producto y·y'."),
    ],
    "aplicaciones": [
        {
            "titulo": "Mezclas en un tanque",
            "latex": r"\frac{dA}{dt}+\frac{r}{V}A=r\,c_{\text{entrada}}",
            "texto": "A(t) es la cantidad de sal en un tanque de volumen V al "
                     "que entra y sale líquido con caudal r. Permite saber "
                     "cuánta sustancia habrá en el tanque en cada instante, "
                     "por ejemplo en plantas de tratamiento de agua.",
        },
        {
            "titulo": "Circuito RC (carga de un capacitor)",
            "latex": r"R\frac{dq}{dt}+\frac{1}{C}q=E(t)",
            "texto": "Describe cómo se carga y descarga un capacitor. Está "
                     "detrás del flash de una cámara y de los temporizadores "
                     "electrónicos.",
        },
        {
            "titulo": "Circuito RL",
            "latex": r"L\frac{di}{dt}+R\,i=E(t)",
            "texto": "La corriente en una bobina no cambia de golpe: crece "
                     "siguiendo esta ecuación lineal. Se usa en el diseño de "
                     "motores y fuentes de alimentación.",
        },
        {
            "titulo": "Caída con resistencia del aire",
            "latex": r"m\frac{dv}{dt}+k\,v=mg",
            "texto": "Explica por qué un paracaidista alcanza una velocidad "
                     "límite v = mg/k en lugar de acelerar indefinidamente.",
        },
    ],
    "formulas": [
        {
            "nombre": "Forma estándar",
            "latex": r"y'+P(x)\,y=Q(x)",
            "simbolos": {
                "y'": "Primera derivada de y respecto de x.",
                "P(x)": "Coeficiente que multiplica a y.",
                "Q(x)": "Término independiente (no contiene a y).",
            },
            "cuando": "Siempre: el método exige esta forma.",
            "como": "Pasar los términos con y al lado izquierdo y el resto "
                    "al derecho, con coeficiente 1 en y'.",
        },
        {
            "nombre": "Normalización",
            "latex": r"a_1(x)\,y'+a_0(x)\,y=g(x)\;\Rightarrow\;"
                     r"P(x)=\frac{a_0(x)}{a_1(x)},\quad Q(x)=\frac{g(x)}{a_1(x)}",
            "simbolos": {
                "a₁(x)": "Coeficiente de y' en la ecuación original.",
                "a₀(x)": "Coeficiente de y en la ecuación original.",
                "g(x)": "Término independiente en la ecuación original.",
            },
            "cuando": "Si y' tiene un coeficiente distinto de 1.",
            "como": "Dividir toda la ecuación entre a₁(x), donde a₁(x) ≠ 0.",
        },
        {
            "nombre": "Solución general",
            "latex": r"y=\frac{1}{\mu(x)}\left(\int\mu(x)\,Q(x)\,dx+C\right),"
                     r"\qquad \mu(x)=e^{\int P(x)\,dx}",
            "simbolos": {
                "μ(x)": "Factor integrante.",
                "C": "Constante de integración.",
            },
            "cuando": "Después de identificar P(x) y Q(x).",
            "como": "Calcular μ, multiplicar por Q, integrar, sumar C y "
                    "dividir entre μ.",
        },
        {
            "nombre": "Caso homogéneo (Q(x) = 0)",
            "latex": r"y'+P(x)\,y=0\;\Rightarrow\;y=C\,e^{-\int P(x)\,dx}",
            "simbolos": {
                "C": "Constante de integración.",
            },
            "cuando": "Cuando no hay término independiente.",
            "como": "La ecuación también es separable; la fórmula general "
                    "se reduce a esta expresión.",
        },
    ],
}


FACTOR_INTEGRANTE = {
    "que_es": [
        "El factor integrante es una función μ(x) por la que se multiplica "
        "una ecuación diferencial lineal de primer orden para que pueda "
        "integrarse directamente. Su papel es convertir el lado izquierdo de "
        "la ecuación en la derivada de un producto.",
        "Es la herramienta que resuelve cualquier ecuación lineal "
        "y' + P(x)y = Q(x): una vez calculado μ(x), el resto del "
        "procedimiento es integrar y despejar.",
    ],
    "explicacion": [
        "La regla del producto dice que (μ·y)' = μ'·y + μ·y'. Si se "
        "multiplica la ecuación y' + P(x)y = Q(x) por μ, el lado izquierdo "
        "queda μ·y' + μ·P(x)·y. Los dos lados coinciden cuando μ' = P(x)·μ.",
        "Esa condición es una ecuación separable cuya solución es "
        "μ(x) = e^(∫P(x)dx). Por eso el factor integrante siempre se obtiene "
        "integrando P(x) y usando el resultado como exponente de e (sin "
        "agregar constante, porque basta con un factor).",
        "Con μ calculado, la ecuación se escribe (μ·y)' = μ·Q(x). Se integran "
        "ambos lados, se suma la constante C y se divide entre μ para "
        "obtener y.",
    ],
    "condiciones": [
        "La ecuación es lineal de primer orden.",
        "Está escrita en forma estándar, con coeficiente 1 en y'.",
    ],
    "pasos": [
        "Escribir la ecuación en forma estándar e identificar P(x) y Q(x).",
        "Calcular ∫P(x)dx (sin constante).",
        "Calcular el factor integrante μ(x) = e^(∫P(x)dx).",
        "Multiplicar toda la ecuación por μ(x).",
        "Reconocer el lado izquierdo como (μ(x)·y)'.",
        "Integrar ambos lados: μ(x)·y = ∫μ(x)Q(x)dx + C.",
        "Despejar y y aplicar la condición inicial, si existe.",
    ],
    "deduccion": {
        "titulo": "¿Por qué funciona? Deducción de la fórmula",
        "pasos": [
            ("Se multiplica la ecuación por μ(x):",
             r"\mu y'+\mu P(x)\,y=\mu Q(x)"),
            ("La regla del producto dice:",
             r"(\mu y)'=\mu' y+\mu y'"),
            ("Para que ambos lados coincidan se exige:",
             r"\mu'=P(x)\,\mu"),
            ("Esta condición es separable:",
             r"\frac{\mu'}{\mu}=P(x)\;\Rightarrow\;\ln|\mu|=\int P(x)\,dx"),
            ("Despejando:",
             r"\mu(x)=e^{\int P(x)\,dx}"),
            ("Y la ecuación queda:",
             r"(\mu y)'=\mu Q(x)"),
        ],
    },
    "aplicaciones": [
        {
            "titulo": "Carga de un capacitor",
            "latex": r"\frac{dq}{dt}+\frac{1}{RC}q=\frac{E}{R}\;\Rightarrow\;"
                     r"\mu(t)=e^{t/RC}",
            "texto": "El factor integrante e^(t/RC) permite obtener "
                     "q(t) = CE(1 − e^(−t/RC)): el capacitor se carga rápido "
                     "al principio y luego cada vez más despacio.",
        },
        {
            "titulo": "Contaminación en un lago",
            "latex": r"\frac{dA}{dt}+\frac{r}{V}A=r\,c(t)",
            "texto": "Con μ(t) = e^(rt/V) se calcula cuánto contaminante queda "
                     "en un lago cuando el río que lo alimenta cambia de "
                     "concentración con el tiempo.",
        },
        {
            "titulo": "Población con migración",
            "latex": r"\frac{dP}{dt}-kP=-m",
            "texto": "Una población que crece a tasa k pero pierde m individuos "
                     "por unidad de tiempo. El factor μ(t) = e^(−kt) indica si "
                     "la población crecerá o se extinguirá.",
        },
    ],
    "formulas": [
        {
            "nombre": "Factor integrante",
            "latex": r"\mu(x)=e^{\int P(x)\,dx}",
            "simbolos": {
                "μ(x)": "Factor integrante.",
                "P(x)": "Coeficiente de y en la forma estándar.",
                "e": "Base de los logaritmos naturales.",
            },
            "cuando": "En toda ecuación lineal de primer orden.",
            "como": "Integrar P(x) sin agregar constante y usar el "
                    "resultado como exponente de e.",
        },
        {
            "nombre": "Propiedad del factor integrante",
            "latex": r"\mu'(x)=P(x)\,\mu(x)",
            "simbolos": {
                "μ'(x)": "Derivada del factor integrante.",
            },
            "cuando": "Para comprobar que μ está bien calculado.",
            "como": "Derivar μ y verificar que es igual a P·μ.",
        },
        {
            "nombre": "Ecuación transformada",
            "latex": r"\frac{d}{dx}\big(\mu(x)\,y\big)=\mu(x)\,Q(x)",
            "simbolos": {
                "μ(x)·y": "Producto cuya derivada es el lado izquierdo.",
            },
            "cuando": "Después de multiplicar la ecuación por μ(x).",
            "como": "Integrar ambos lados respecto de x.",
        },
        {
            "nombre": "Solución",
            "latex": r"y=\frac{1}{\mu(x)}\left(\int\mu(x)\,Q(x)\,dx+C\right)",
            "simbolos": {
                "C": "Constante de integración.",
            },
            "cuando": "Al final del procedimiento.",
            "como": "Dividir entre μ(x); con y(x₀) = y₀ se calcula C.",
        },
    ],
}


EXACTAS = {
    "que_es": [
        "Una ecuación diferencial exacta es una ecuación escrita con "
        "diferenciales, M(x,y)dx + N(x,y)dy = 0, cuyo lado izquierdo es la "
        "diferencial total de una función F(x,y), llamada función potencial.",
        "Si eso ocurre, la ecuación dice que F no cambia: dF = 0. Por lo "
        "tanto, las soluciones son las curvas en las que F es constante, es "
        "decir, las curvas de nivel F(x,y) = C.",
    ],
    "explicacion": [
        "Para saber si la ecuación es exacta se comparan dos derivadas "
        "parciales: la de M respecto de y y la de N respecto de x. Si son "
        "iguales (M_y = N_x), existe la función potencial; si no, la ecuación "
        "no es exacta y hay que usar otro método.",
        "Cuando es exacta, F se reconstruye «al revés»: como F_x = M, se "
        "integra M respecto de x. La constante de esa integración puede "
        "depender de y, por eso se escribe g(y). Luego se deriva respecto de "
        "y y se iguala a N; de ahí sale g'(y), que se integra para completar "
        "F. La solución general es F(x,y) = C.",
    ],
    "condiciones": [
        "La ecuación está escrita como M(x,y)dx + N(x,y)dy = 0.",
        "M, N y sus derivadas parciales son continuas en la región.",
        "Se cumple la condición de exactitud ∂M/∂y = ∂N/∂x.",
    ],
    "pasos": [
        "Identificar M(x,y), el coeficiente de dx, y N(x,y), el de dy.",
        "Calcular M_y = ∂M/∂y.",
        "Calcular N_x = ∂N/∂x.",
        "Verificar la exactitud: M_y = N_x. Si no se cumple, el método "
        "no se aplica (ver Ecuaciones no exactas).",
        "Integrar M respecto de x: F(x,y) = ∫M dx + g(y).",
        "Derivar F respecto de y, igualar a N, obtener g'(y) e integrarla "
        "para hallar g(y).",
        "Construir F(x,y) y escribir la solución general F(x,y) = C.",
    ],
    "ejemplos_si": [
        r"(2x+y)\,dx+(x+2y)\,dy=0",
        r"x\,dx+y\,dy=0",
        r"2xy\,dx+x^2\,dy=0",
    ],
    "ejemplos_no": [
        (r"y\,dx+2x\,dy=0", "M_y = 1 y N_x = 2: no son iguales."),
    ],
    "aplicaciones": [
        {
            "titulo": "Campos de fuerza conservativos",
            "latex": r"\vec F=\nabla\varphi\;\Leftrightarrow\;M_y=N_x",
            "texto": "En física, un campo de fuerza (gravedad, electrostática) "
                     "es conservativo cuando proviene de un potencial. La "
                     "condición de exactitud es exactamente la prueba de que "
                     "el trabajo no depende del camino.",
        },
        {
            "titulo": "Líneas equipotenciales",
            "latex": r"F(x,y)=C",
            "texto": "Las curvas de nivel de la función potencial son las "
                     "líneas equipotenciales de un campo eléctrico o las "
                     "curvas de igual altura en un mapa topográfico.",
        },
        {
            "titulo": "Termodinámica",
            "latex": r"dU=\left(\frac{\partial U}{\partial S}\right)dS+"
                     r"\left(\frac{\partial U}{\partial V}\right)dV",
            "texto": "Las funciones de estado, como la energía interna U, "
                     "tienen diferenciales exactas: su cambio depende solo del "
                     "estado inicial y final, no del proceso.",
        },
    ],
    "formulas": [
        {
            "nombre": "Forma general",
            "latex": r"M(x,y)\,dx+N(x,y)\,dy=0",
            "simbolos": {
                "M(x,y)": "Coeficiente de dx.",
                "N(x,y)": "Coeficiente de dy.",
            },
            "cuando": "Para identificar M y N.",
            "como": "Pasar todo al lado izquierdo y agrupar los términos "
                    "que acompañan a dx y a dy.",
        },
        {
            "nombre": "Condición de exactitud",
            "latex": r"\frac{\partial M}{\partial y}=\frac{\partial N}{\partial x}",
            "simbolos": {
                "∂M/∂y (M_y)": "Derivada parcial de M respecto de y (x constante).",
                "∂N/∂x (N_x)": "Derivada parcial de N respecto de x (y constante).",
            },
            "cuando": "Antes de buscar la función potencial.",
            "como": "Calcular ambas derivadas y compararlas.",
        },
        {
            "nombre": "Función potencial",
            "latex": r"F_x=M(x,y),\qquad F_y=N(x,y)",
            "simbolos": {
                "F(x,y)": "Función potencial.",
                "F_x, F_y": "Derivadas parciales de F.",
            },
            "cuando": "Cuando la ecuación es exacta.",
            "como": "Buscar F cuyas derivadas parciales sean M y N.",
        },
        {
            "nombre": "Construcción de F",
            "latex": r"F(x,y)=\int M(x,y)\,dx+g(y),\qquad "
                     r"g'(y)=N-\frac{\partial}{\partial y}\int M\,dx",
            "simbolos": {
                "g(y)": "\"Constante\" de integración que puede depender de y.",
                "g'(y)": "Derivada de g; no debe depender de x.",
            },
            "cuando": "Después de verificar la exactitud.",
            "como": "Integrar M en x, derivar en y, igualar a N, despejar "
                    "g'(y) e integrar.",
        },
        {
            "nombre": "Solución general",
            "latex": r"F(x,y)=C",
            "simbolos": {
                "C": "Constante; cada valor da una curva de nivel.",
            },
            "cuando": "Al final del procedimiento.",
            "como": "Igualar la función potencial a una constante. Con una "
                    "condición inicial, C = F(x₀, y₀).",
        },
    ],
}


NO_EXACTAS = {
    "que_es": [
        "Una ecuación diferencial no exacta es una ecuación de la forma "
        "M(x,y)dx + N(x,y)dy = 0 que no cumple la condición de exactitud: "
        "la derivada de M respecto de y es distinta de la derivada de N "
        "respecto de x.",
        "Esto significa que su lado izquierdo no es la diferencial de "
        "ninguna función potencial, así que el método de ecuaciones exactas "
        "no se puede aplicar tal como está.",
    ],
    "explicacion": [
        "Reconocer una ecuación no exacta es el paso que decide qué método "
        "usar. Se identifican M y N, se calculan M_y y N_x con derivadas "
        "parciales y se comparan. Si la diferencia M_y − N_x no es cero, la "
        "ecuación es no exacta.",
        "Eso no quiere decir que no tenga solución. Muchas veces existe una "
        "función μ, llamada factor integrante, que al multiplicar la ecuación "
        "la vuelve exacta. Para saber si μ depende solo de x o solo de y se "
        "calculan dos cocientes; si alguno depende de una sola variable, el "
        "factor existe y se calcula en el módulo siguiente.",
    ],
    "condiciones": [
        "La ecuación está escrita como M(x,y)dx + N(x,y)dy = 0.",
        "Las derivadas parciales M_y y N_x son distintas.",
    ],
    "pasos": [
        "Identificar M(x,y) y N(x,y).",
        "Calcular M_y = ∂M/∂y y N_x = ∂N/∂x.",
        "Comparar: si M_y ≠ N_x, la ecuación no es exacta.",
        "Calcular la diferencia M_y − N_x, que mide cuánto falta para "
        "ser exacta.",
        "Investigar si existe un factor integrante que dependa solo de x "
        "o solo de y (ver el siguiente método).",
    ],
    "ejemplos_si": [
        r"y\,dx+2x\,dy=0",
        r"dx+(x+2y)\,dy=0",
        r"(x^2+y)\,dx-x\,dy=0",
    ],
    "ejemplos_no": [
        (r"(2x+y)\,dx+(x+2y)\,dy=0", "M_y = N_x = 1: es exacta."),
    ],
    "aplicaciones": [
        {
            "titulo": "Calor y trabajo en termodinámica",
            "latex": r"\delta Q=dU+p\,dV",
            "texto": "El calor δQ y el trabajo δW no son diferenciales "
                     "exactas: su valor depende del proceso seguido, no solo "
                     "del estado inicial y final. Detectar que una diferencial "
                     "no es exacta indica que la cantidad depende del camino.",
        },
        {
            "titulo": "Fuerzas no conservativas",
            "latex": r"M_y\neq N_x",
            "texto": "Con rozamiento, el trabajo realizado para ir de un punto "
                     "a otro depende de la trayectoria. La prueba M_y ≠ N_x "
                     "muestra que no existe una energía potencial.",
        },
        {
            "titulo": "Elegir el método correcto",
            "latex": None,
            "texto": "En ingeniería, antes de resolver una ecuación se "
                     "identifica su tipo. Saber que es no exacta evita aplicar "
                     "un método que daría un resultado falso.",
        },
    ],
    "formulas": [
        {
            "nombre": "Prueba de no exactitud",
            "latex": r"\frac{\partial M}{\partial y}\neq\frac{\partial N}{\partial x}",
            "simbolos": {
                "M_y": "Derivada parcial de M respecto de y.",
                "N_x": "Derivada parcial de N respecto de x.",
            },
            "cuando": "Para clasificar la ecuación.",
            "como": "Calcular ambas derivadas con SymPy y compararlas.",
        },
        {
            "nombre": "Diferencia de las derivadas",
            "latex": r"M_y-N_x",
            "simbolos": {
                "M_y − N_x": "Es 0 si la ecuación es exacta.",
            },
            "cuando": "Para construir los criterios de factor integrante.",
            "como": "Restar las derivadas y simplificar.",
        },
        {
            "nombre": "Criterios de factor integrante",
            "latex": r"\frac{M_y-N_x}{N}=h(x)\qquad\text{o}\qquad"
                     r"\frac{N_x-M_y}{M}=k(y)",
            "simbolos": {
                "h(x)": "Cociente que depende solo de x.",
                "k(y)": "Cociente que depende solo de y.",
            },
            "cuando": "Después de confirmar que no es exacta.",
            "como": "Si alguno depende de una sola variable, existe un "
                    "factor integrante sencillo.",
        },
    ],
}


FACTOR_INTEGRANTE_NO_EXACTAS = {
    "que_es": [
        "Un factor integrante para una ecuación no exacta es una función μ "
        "que, al multiplicar los dos coeficientes M y N, convierte la "
        "ecuación en exacta. Después se resuelve con el método de ecuaciones "
        "exactas.",
        "En este curso se estudian los dos casos más comunes: cuando μ "
        "depende solo de x, μ(x), y cuando depende solo de y, μ(y).",
    ],
    "explicacion": [
        "Se busca μ para que la nueva ecuación μM dx + μN dy = 0 cumpla "
        "(μM)_y = (μN)_x. Si se supone que μ depende solo de x, esa condición "
        "se reduce a μ'/μ = (M_y − N_x)/N; por eso ese cociente debe depender "
        "únicamente de x. Si se supone que μ depende solo de y, se llega a "
        "μ'/μ = (N_x − M_y)/M, que debe depender únicamente de y.",
        "Cuando uno de los cocientes cumple la condición, se integra y se "
        "toma la exponencial para obtener μ. Luego se multiplican M y N por "
        "μ, se verifica que la nueva ecuación sea exacta y se construye la "
        "función potencial.",
        "Si ninguno de los dos cocientes depende de una sola variable, estas "
        "fórmulas no sirven. El programa lo indica en lugar de inventar un "
        "factor.",
    ],
    "condiciones": [
        "La ecuación es no exacta: M_y ≠ N_x.",
        "Para μ(x): el cociente (M_y − N_x)/N depende solo de x.",
        "Para μ(y): el cociente (N_x − M_y)/M depende solo de y.",
    ],
    "pasos": [
        "Identificar M y N y comprobar que M_y ≠ N_x.",
        "Calcular el cociente (M_y − N_x)/N; si depende solo de x, "
        "calcular μ(x).",
        "Si no, calcular (N_x − M_y)/M; si depende solo de y, calcular μ(y).",
        "Multiplicar M y N por μ.",
        "Verificar que la nueva ecuación es exacta: (μM)_y = (μN)_x.",
        "Resolver la ecuación exacta y escribir F(x,y) = C.",
    ],
    "ejemplos_si": [
        r"y\,dx+2x\,dy=0\quad(\mu(x))",
        r"dx+(x+2y)\,dy=0\quad(\mu(y))",
    ],
    "ejemplos_no": [
        (r"(x+y)\,dx+(x^2+y)\,dy=0",
         "ninguno de los dos cocientes depende de una sola variable."),
    ],
    "aplicaciones": [
        {
            "titulo": "La entropía: el factor integrante más famoso",
            "latex": r"dS=\frac{1}{T}\,\delta Q_{\text{rev}}",
            "texto": "El calor δQ no es una diferencial exacta, pero al "
                     "multiplicarlo por el factor integrante 1/T se obtiene "
                     "dS, que sí lo es. Así se define la entropía, una de las "
                     "magnitudes centrales de la física.",
        },
        {
            "titulo": "Trayectorias ortogonales",
            "latex": None,
            "texto": "Al buscar curvas que cortan en ángulo recto a una "
                     "familia (líneas de corriente y equipotenciales), suelen "
                     "aparecer ecuaciones no exactas que se resuelven con un "
                     "factor integrante.",
        },
        {
            "titulo": "Recuperar una función potencial",
            "latex": r"\mu M\,dx+\mu N\,dy=dF",
            "texto": "En economía y física, multiplicar por un factor "
                     "adecuado permite encontrar una cantidad que se conserva "
                     "aunque la ecuación original no lo mostrara.",
        },
    ],
    "formulas": [
        {
            "nombre": "Factor integrante que depende de x",
            "latex": r"\mu(x)=e^{\int\frac{M_y-N_x}{N}\,dx}",
            "simbolos": {
                "μ(x)": "Factor integrante en función de x.",
                "(M_y − N_x)/N": "Debe depender solo de x.",
            },
            "cuando": "Si el cociente no contiene y.",
            "como": "Integrar el cociente respecto de x y usarlo como "
                    "exponente de e.",
        },
        {
            "nombre": "Factor integrante que depende de y",
            "latex": r"\mu(y)=e^{\int\frac{N_x-M_y}{M}\,dy}",
            "simbolos": {
                "μ(y)": "Factor integrante en función de y.",
                "(N_x − M_y)/M": "Debe depender solo de y.",
            },
            "cuando": "Si el cociente no contiene x.",
            "como": "Integrar el cociente respecto de y y usarlo como "
                    "exponente de e.",
        },
        {
            "nombre": "Verificación de la nueva ecuación",
            "latex": r"\frac{\partial(\mu M)}{\partial y}=\frac{\partial(\mu N)}{\partial x}",
            "simbolos": {
                "μM, μN": "Coeficientes después de multiplicar por μ.",
            },
            "cuando": "Siempre, después de multiplicar.",
            "como": "Calcular ambas derivadas; deben ser iguales.",
        },
        {
            "nombre": "Solución",
            "latex": r"F(x,y)=C,\qquad F_x=\mu M,\;F_y=\mu N",
            "simbolos": {
                "F(x,y)": "Función potencial de la ecuación transformada.",
            },
            "cuando": "Al final del procedimiento.",
            "como": "Aplicar el método de ecuaciones exactas a μM y μN.",
        },
    ],
}
