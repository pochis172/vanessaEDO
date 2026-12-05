"""
Pruebas de la corrección final.

1. x dx + y dy = 0 se reconoce como variables separables (✅).
2. dy/dx = |x| da y = x·|x|/2 + C (no x²/2 + C); |y| y otros casos por
   tramos que no se pueden garantizar se rechazan con un mensaje claro.
3. y' + k*y = x con condición inicial (constante simbólica) funciona en
   los módulos de ecuaciones lineales y de factor integrante.
4. La Ayuda ya no muestra la fila «símbolos no permitidos: xy», el
   manual indica Python 3.14.5 y las gráficas no imprimen en la consola.

Ejecutar con:  python -m pruebas.prueba_correccion_final
"""

import contextlib
import io
import unittest
from pathlib import Path

import sympy as sp
from streamlit.testing.v1 import AppTest

from src.core.parser import x
from src.core.verificacion import verificar_para_modulo
from src.metodos.lineales import resolver_lineal
from src.metodos.motor_factor_integrante import resolver_factor_integrante
from src.metodos.variables_separables import resolver_separable


def _derivada_numerica(expresion, punto, h=sp.Rational(1, 10**6)):
    izquierda = sp.N(expresion.subs(x, punto - h), 30)
    derecha = sp.N(expresion.subs(x, punto + h), 30)
    return float((derecha - izquierda) / (2 * h))


class Punto1FormaDiferencialSeparable(unittest.TestCase):

    def test_x_dx_mas_y_dy_es_separable(self):
        corresponde, mensaje = verificar_para_modulo(
            "x dx + y dy = 0", "separables"
        )
        self.assertIs(corresponde, True)
        self.assertIn("variables separables", mensaje)

    def test_otras_formas_diferenciales_separables(self):
        for texto in (
            "x*dx + y*dy = 0",
            "e^y dy - x dx = 0",
            "y dx - x dy = 0",
            "x*y dx + (x^2+1) dy = 0",
        ):
            with self.subTest(texto=texto):
                corresponde, _ = verificar_para_modulo(texto, "separables")
                self.assertIs(corresponde, True)

    def test_forma_diferencial_no_separable_sigue_rechazada(self):
        corresponde, mensaje = verificar_para_modulo(
            "(x+y)dx + dy = 0", "separables"
        )
        self.assertIs(corresponde, False)
        self.assertIn("No corresponde", mensaje)

    def test_el_motor_resuelve_y_verifica_x_dx_mas_y_dy(self):
        r = resolver_separable("x dx + y dy = 0", True, 0, 2)
        self.assertTrue(r["verificada"])
        self.assertEqual(sp.simplify(r["solucion_particular"].rhs**2), 4 - x**2)


class Punto2ValorAbsoluto(unittest.TestCase):

    def test_dy_dx_valor_absoluto_de_x(self):
        r = resolver_separable("dy/dx = |x|", False, 0, 1)
        self.assertEqual(r["integral_x"], x * sp.Abs(x) / 2)
        self.assertTrue(r["verificada"])
        # La solución no puede ser x²/2 + C: para x < 0 la pendiente
        # debe ser |x| > 0.
        rhs = r["solucion_general"].rhs.subs(sp.Symbol("C1"), 0)
        for punto in (-3, -1, sp.Rational(-1, 2), sp.Rational(1, 2), 2):
            with self.subTest(x=punto):
                self.assertAlmostEqual(
                    _derivada_numerica(rhs, punto), abs(float(punto)), places=5
                )

    def test_dy_dx_valor_absoluto_con_condicion_inicial_negativa(self):
        r = resolver_separable("dy/dx = |x|", True, -2, 1)
        self.assertTrue(r["verificada"])
        self.assertEqual(
            sp.simplify(r["solucion_particular"].rhs - (x * sp.Abs(x) / 2 + 3)),
            0,
        )

    def test_otros_casos_con_valor_absoluto_en_x(self):
        casos = {
            "dy/dx = |x-1|": (x - 1) * sp.Abs(x - 1) / 2,
            "dy/dx = |x|*y": x * sp.Abs(x) / 2,
            "dy/dx = |x^2+1|": x**3 / 3 + x,
        }
        for texto, integral in casos.items():
            with self.subTest(texto=texto):
                r = resolver_separable(texto, True, -1, 1)
                self.assertTrue(r["verificada"])
                self.assertEqual(sp.simplify(r["integral_x"] - integral), 0)

    def test_valor_absoluto_de_y_se_rechaza_con_mensaje_claro(self):
        for texto in ("dy/dx = |y|", "dy/dx = x*|y|"):
            with self.subTest(texto=texto):
                with self.assertRaisesRegex(ValueError, "signo de y"):
                    resolver_separable(texto, False, 0, 1)

    def test_tramos_no_garantizados_se_rechazan(self):
        for texto in ("dy/dx = |sin(x)|", "dy/dx = 1/|x|"):
            with self.subTest(texto=texto):
                with self.assertRaisesRegex(ValueError, "por intervalos"):
                    resolver_separable(texto, False, 0, 1)

    def test_lineal_con_valor_absoluto_queda_verificada(self):
        for motor in (resolver_lineal, resolver_factor_integrante):
            with self.subTest(motor=motor.__module__):
                r = motor("y' + y = |x|", True, 0, 1)
                self.assertTrue(r["verificada"])


class Punto3ConstantesSimbolicas(unittest.TestCase):

    def _comprobar(self, motor):
        r = motor("y' + k*y = x", True, 0, 1)
        self.assertTrue(r["verificada"])
        rhs = r["solucion_particular"].rhs
        self.assertFalse(rhs.has(sp.Piecewise))
        self.assertEqual(sp.simplify(rhs.subs(x, 0)), 1)
        k = next(s for s in rhs.free_symbols if s.name == "k")
        self.assertEqual(sp.simplify(sp.diff(rhs, x) + k * rhs - x), 0)
        self.assertTrue(any("k" in s and "distinta de cero" in s
                            for s in r["supuestos"]))

    def test_motor_ecuaciones_lineales(self):
        self._comprobar(resolver_lineal)

    def test_motor_factor_integrante(self):
        self._comprobar(resolver_factor_integrante)

    def test_sin_condicion_inicial_no_hay_casos(self):
        r = resolver_lineal("y' + k*y = x", False)
        self.assertTrue(r["verificada"])
        self.assertFalse(r["solucion_general"].rhs.has(sp.Piecewise))

    def test_sin_constantes_no_hay_supuestos(self):
        r = resolver_lineal("y' + 2*y = x", True, 0, 1)
        self.assertEqual(r["supuestos"], [])


class Punto4InterfazYTextos(unittest.TestCase):

    def crear_app(self):
        ruta_app = Path(__file__).resolve().parents[1] / "app.py"
        return AppTest.from_file(str(ruta_app), default_timeout=60).run()

    def test_ayuda_sin_fila_de_simbolos_no_permitidos(self):
        app = self.crear_app()
        app.button(key="menu_ayuda").click().run()
        self.assertEqual(len(app.exception), 0)
        textos = " ".join(str(tabla.value) for tabla in app.table)
        self.assertIn("no es de variables separables", textos)
        self.assertNotIn("símbolos no permitidos", textos)
        self.assertNotIn("Escribe x*y con signo", textos)

    def test_manual_indica_python_3_14_5(self):
        app = self.crear_app()
        app.button(key="menu_manual").click().run()
        self.assertEqual(len(app.exception), 0)
        markdown = " ".join(m.value for m in app.markdown)
        self.assertIn("Python 3.14.5 (incluido en el instalador)", markdown)

    def test_notificacion_separables_en_la_pizarra(self):
        app = self.crear_app()
        app.button(key="menu_separables").click().run()
        app.text_input(key="ecuacion_separable").set_value(
            "x dx + y dy = 0"
        ).run()
        self.assertEqual(len(app.exception), 0)
        exitos = " ".join(s.value for s in app.success)
        errores = " ".join(e.value for e in app.error)
        self.assertIn("variables separables", exitos)
        self.assertNotIn("No corresponde", errores)

    def test_graficas_no_imprimen_en_la_consola(self):
        from src.ui.graficas import crear_grafica_solucion

        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            crear_grafica_solucion(sp.Eq(sp.Function("y")(x), x**2))
        self.assertEqual(salida.getvalue(), "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
