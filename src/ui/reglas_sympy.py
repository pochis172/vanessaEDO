"""
Reglas de derivación e integración que explican el desarrollo de la
calculadora SymPy.

- Integración: se recorre el árbol de reglas que devuelve
  sympy.integrals.manualintegrate.integral_steps, es decir, las reglas
  que SymPy realmente aplica (potencia, factor constante, suma, partes,
  sustitución...). Cada paso muestra su resultado calculado con
  rule.eval().
- Derivación: SymPy no expone sus pasos, así que la regla se identifica
  a partir de la estructura de la expresión (suma, producto, potencia,
  cadena...) y cada derivada parcial se calcula con sp.diff.

No usa Streamlit.
"""

import dataclasses

import sympy as sp
from sympy.integrals.manualintegrate import integral_steps


_U = sp.Symbol("u")
L = sp.latex


def _limpiar(expresion):
    """Muestra la variable auxiliar de sustitución _u como u."""
    expresion = sp.sympify(expresion)
    reemplazos = {s: _U for s in expresion.free_symbols if s.name == "_u"}
    return expresion.subs(reemplazos) if reemplazos else expresion


def _descripcion_integral(regla):
    nombre = type(regla).__name__
    if nombre == "PowerRule":
        return (f"Regla de la potencia: ∫uⁿ du = uⁿ⁺¹/(n + 1), con u = "
                f"{sp.sstr(_limpiar(regla.base))} y n = {sp.sstr(regla.exp)}.")
    if nombre == "ConstantRule":
        return "Regla de la constante: ∫c dx = c·x."
    if nombre == "ConstantTimesRule":
        return (f"Regla del factor constante: la constante "
                f"{sp.sstr(regla.constant)} sale fuera de la integral.")
    if nombre == "AddRule":
        return "Regla de la suma: se integra cada término por separado."
    if nombre == "ExpRule":
        return "Regla de la exponencial: ∫eᵘ du = eᵘ."
    if nombre == "ReciprocalRule":
        return "Regla del recíproco: ∫(1/u) du = ln|u|."
    if nombre == "PartsRule":
        return (f"Integración por partes: ∫u dv = u·v − ∫v du, con "
                f"u = {sp.sstr(_limpiar(regla.u))} y dv = "
                f"{sp.sstr(_limpiar(regla.dv))} dx.")
    if nombre == "CyclicPartsRule":
        return "Integración por partes cíclica: la integral reaparece y se despeja."
    if nombre == "URule":
        return (f"Sustitución (cambio de variable): u = "
                f"{sp.sstr(_limpiar(regla.u_func))}.")
    if nombre == "RewriteRule":
        return (f"Se reescribe el integrando como "
                f"{sp.sstr(_limpiar(regla.rewritten))}.")
    if nombre == "ArctanRule":
        return "Regla del arco tangente: ∫du/(1 + u²) = arctan(u)."
    if nombre in ("SinRule", "CosRule", "SecTanRule", "CscCotRule",
                  "Sec2Rule", "Csc2Rule", "TrigRule"):
        return "Integral trigonométrica inmediata (tabla de integrales)."
    return f"Regla de SymPy: {nombre}."


def _hijos(regla):
    hijos = []
    for campo in dataclasses.fields(regla):
        valor = getattr(regla, campo.name)
        if dataclasses.is_dataclass(valor):
            hijos.append(valor)
        elif isinstance(valor, (list, tuple)):
            hijos.extend(v for v in valor if dataclasses.is_dataclass(v))
    return hijos


def pasos_integral(expresion, variable, maximo=12):
    """
    Devuelve [(descripción, latex)] con las reglas que SymPy aplicó, o
    una lista vacía si SymPy no encontró una regla manual (en ese caso
    usa algoritmos generales y no hay una secuencia única que mostrar).
    """
    try:
        raiz = integral_steps(expresion, variable)
    except Exception:
        return []

    v = sp.latex(variable)
    pasos = []

    def visitar(regla):
        if len(pasos) >= maximo:
            return
        nombre = type(regla).__name__
        if nombre == "DontKnowRule":
            raise LookupError
        if nombre == "AlternativeRule":
            # SymPy evalúa la primera alternativa.
            visitar(regla.alternatives[0])
            return
        variable_regla = _limpiar(getattr(regla, "variable", variable))
        paso = (
            _descripcion_integral(regla),
            rf"\int {L(_limpiar(regla.integrand))}\,d{L(variable_regla)} = "
            + L(_limpiar(regla.eval())),
        )
        if paso not in pasos:
            pasos.append(paso)
        for hijo in _hijos(regla):
            visitar(hijo)

    try:
        visitar(raiz)
    except LookupError:
        return []
    return pasos


def pasos_derivada(expresion, variable, maximo=10):
    """
    Identifica la regla de derivación de cada parte de la expresión
    (según su estructura) y calcula su derivada con sp.diff.
    """
    v = L(variable)
    pasos = []
    vistos = set()

    def d(e):
        return rf"\frac{{d}}{{d{v}}}\left({L(e)}\right) = {L(sp.diff(e, variable))}"

    def visitar(e):
        if len(pasos) >= maximo or e in vistos or not e.has(variable):
            return
        vistos.add(e)

        if e == variable:
            return
        if isinstance(e, sp.Add):
            pasos.append(("Regla de la suma: la derivada de una suma es la suma "
                          "de las derivadas de sus términos.", d(e)))
            for termino in e.args:
                visitar(termino)
            return
        if isinstance(e, sp.Mul):
            constantes = [f for f in e.args if not f.has(variable)]
            dependientes = [f for f in e.args if f.has(variable)]
            if constantes and len(dependientes) == 1:
                pasos.append((f"Regla del factor constante: {sp.sstr(sp.Mul(*constantes))} "
                              "multiplica a la derivada.", d(e)))
                visitar(dependientes[0])
                return
            divisor = [f for f in dependientes
                       if isinstance(f, sp.Pow) and f.exp.is_negative]
            if divisor and len(dependientes) == 2:
                pasos.append(("Regla del cociente: (u/w)' = (u'·w − u·w')/w².", d(e)))
            else:
                pasos.append(("Regla del producto: (u·w)' = u'·w + u·w'.", d(e)))
            for factor in dependientes:
                visitar(factor)
            return
        if isinstance(e, sp.Pow):
            base, exponente = e.args
            if base.has(variable) and not exponente.has(variable):
                texto = (f"Regla de la potencia: d/d{variable}(uⁿ) = n·uⁿ⁻¹·u', "
                         f"con n = {sp.sstr(exponente)}")
                if base != variable:
                    texto += f" y regla de la cadena con u = {sp.sstr(base)}"
                pasos.append((texto + ".", d(e)))
                visitar(base)
            elif exponente.has(variable) and not base.has(variable):
                pasos.append((f"Regla de la exponencial de base {sp.sstr(base)}: "
                              "(aᵘ)' = aᵘ·ln(a)·u'.", d(e)))
                visitar(exponente)
            else:
                pasos.append(("Derivación logarítmica: la base y el exponente "
                              "dependen de la variable.", d(e)))
            return
        if isinstance(e, sp.Function):
            argumento = e.args[0] if e.args else variable
            nombre = type(e).__name__
            texto = f"Derivada de la función {nombre}"
            if argumento != variable:
                texto += (f", con regla de la cadena: se multiplica por la "
                          f"derivada de {sp.sstr(argumento)}")
            pasos.append((texto + ".", d(e)))
            visitar(argumento)
            return
        pasos.append(("Se deriva con sp.diff.", d(e)))

    visitar(sp.sympify(expresion))
    return pasos
