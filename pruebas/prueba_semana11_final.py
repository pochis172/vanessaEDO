"""
Pruebas de la versión final (semana 11).

Cubren las correcciones de la entrega final:
- Variables separables: ln|y|, condiciones iniciales negativas y ramas ±.
- Ecuaciones exactas: extracción de M y N sin depender del orden dx/dy.
- Lotka-Volterra: equilibrios y conservación de la cantidad V.

Ejecutar con:  python -m pruebas.prueba_semana11_final
"""

import unittest

import numpy as np
import sympy as sp

from src.core.parser import x, y
from src.metodos.exactas import extraer_mn, resolver_exacta
from src.metodos.variables_separables import resolver_separable
from src.modelos.lotka_volterra import puntos_equilibrio, simular_lotka_volterra


class PruebasSeparables(unittest.TestCase):

    def test_integral_de_1_sobre_y_usa_valor_absoluto(self):
        r = resolver_separable("dy/dx = x*y", False, 0, 1)
        self.assertTrue(r["integral_y"].has(sp.Abs))
        self.assertEqual(r["integral_y"], sp.log(sp.Abs(y)))

    def test_ejemplo_obligatorio_xy_con_y0_igual_1(self):
        r = resolver_separable("dy/dx = x*y", True, 0, 1)
        self.assertEqual(r["solucion_particular"].rhs, sp.exp(x**2 / 2))
        self.assertTrue(r["verificada"])

    def test_condicion_inicial_negativa_da_constante_real(self):
        r = resolver_separable("dy/dx = x*y", True, 0, -1)
        self.assertEqual(r["solucion_particular"].rhs, -sp.exp(x**2 / 2))
        self.assertTrue(r["condicion"]["valor_c"].is_real)
        self.assertTrue(r["verificada"])

    def test_se_conservan_las_dos_ramas_de_la_solucion_general(self):
        r = resolver_separable("dy/dx = x/y", False, 0, 1)
        self.assertEqual(len(r["soluciones_generales"]), 2)

    def test_rama_negativa_se_elige_por_la_condicion_inicial(self):
        r = resolver_separable("dy/dx = x/y", True, 0, -2)
        self.assertEqual(r["solucion_particular"].rhs, -sp.sqrt(x**2 + 4))


class PruebasExactas(unittest.TestCase):

    def test_orden_normal(self):
        self.assertEqual(
            extraer_mn("(2*x+y)dx + (x+2*y)dy = 0"),
            (2 * x + y, x + 2 * y),
        )

    def test_dy_antes_que_dx(self):
        self.assertEqual(extraer_mn("x dy + y dx = 0"), (y, x))
        self.assertEqual(
            extraer_mn("(x+2*y)dy + (2*x+y)dx = 0"),
            (2 * x + y, x + 2 * y),
        )

    def test_ejemplo_obligatorio_potencial(self):
        r = resolver_exacta("(2*x+y)dx + (x+2*y)dy = 0")
        self.assertTrue(r["es_exacta"])
        self.assertEqual(sp.expand(r["potencial"]), x**2 + x * y + y**2)

    def test_practica_x_dx_mas_y_dy(self):
        r = resolver_exacta("x dx + y dy = 0")
        self.assertTrue(r["es_exacta"])
        self.assertEqual(sp.expand(2 * r["potencial"]), x**2 + y**2)

    def test_rechaza_lado_derecho_distinto_de_cero(self):
        with self.assertRaises(ValueError):
            extraer_mn("x dx + y dy = 5")

    def test_rechaza_ecuacion_sin_dx(self):
        with self.assertRaises(ValueError):
            extraer_mn("x dy = 0")


class PruebasLotkaVolterra(unittest.TestCase):

    PARAMETROS = dict(alpha=0.1, beta=0.02, delta=0.01, gamma=0.1)

    def test_equilibrio_de_coexistencia(self):
        eq = puntos_equilibrio(**self.PARAMETROS)
        self.assertAlmostEqual(eq["coexistencia"][0], 10.0)
        self.assertAlmostEqual(eq["coexistencia"][1], 5.0)

    def test_rk4_conserva_la_cantidad_v(self):
        """
        V = δP − γ ln P + βD − α ln D es constante en las soluciones
        exactas; RK4 debe conservarla con error muy pequeño.
        """
        p = self.PARAMETROS
        sim = simular_lotka_volterra(
            presas0=40.0, depredadores0=9.0,
            tiempo_final=80.0, pasos=2000, **p,
        )
        P = np.asarray(sim["presas"])
        D = np.asarray(sim["depredadores"])
        V = (
            p["delta"] * P - p["gamma"] * np.log(P)
            + p["beta"] * D - p["alpha"] * np.log(D)
        )
        variacion_relativa = (V.max() - V.min()) / abs(V[0])
        self.assertLess(variacion_relativa, 1e-4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
