import unittest

import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
from matplotlib.figure import Figure

from src.core.parser import clasificar_ecuacion, parsear_expresion, x, y
from src.metodos.ecuaciones_exactas import (
    render_ecuaciones_exactas,
)
from src.metodos.ecuaciones_lineales import (
    render_ecuaciones_lineales,
)
from src.metodos.exactas import extraer_mn, resolver_exacta
from src.metodos.factor_integrante import render_factor_integrante
from src.metodos.factor_integrante_no_exactas import (
    _resolver_potencial_factor,
    analizar_ecuacion,
    x as x_factor,
    y as y_factor,
)
from src.metodos.lineales import resolver_lineal
from src.metodos.no_exactas import resolver_no_exacta
from src.metodos.variables_separables import resolver_separable
from src.modelos.lotka_volterra import (
    analizar_simulacion,
    derivadas_lotka_volterra,
    puntos_equilibrio,
    simular_lotka_volterra,
)
from src.numerico.evaluador_numpy import evaluar_solucion
from src.ui.graficas import (
    crear_grafica_comparacion_lotka,
    crear_grafica_lotka_volterra,
    crear_plano_fase_lotka,
)
from src.ui.graficas_metodos import (
    crear_curvas_nivel_metodo,
    crear_grafica_factor_metodo,
    crear_grafica_familia_metodo,
    crear_grafica_solucion_metodo,
)


class PruebasSemana8a11(unittest.TestCase):
    def test_importaciones_de_modulos(self):
        self.assertTrue(callable(render_ecuaciones_exactas))
        self.assertTrue(callable(render_ecuaciones_lineales))
        self.assertTrue(callable(render_factor_integrante))

    def test_variables_separables(self):
        resultado = resolver_separable("dy/dx = 3*y", True, 0, 2)
        self.assertTrue(resultado["verificada"])
        self.assertEqual(
            sp.simplify(resultado["solucion_particular"].rhs - 2 * sp.exp(3 * x)),
            0,
        )

    def test_lineal_y_factor_integrante(self):
        resultado = resolver_lineal("dy/dx + 2*y = x", True, 0, 1)
        self.assertTrue(resultado["verificada"])
        self.assertTrue(resultado["verificacion_ecuacion_original"])
        self.assertFalse(resultado["integral"].has(sp.Integral))
        self.assertEqual(
            sp.simplify(resultado["factor_integrante"] - sp.exp(2 * x)),
            0,
        )
        solucion = resultado["solucion_particular"]
        self.assertEqual(
            sp.simplify(solucion.rhs.subs(x, 0) - 1),
            0,
        )

    def test_lineal_rechaza_division_que_pierde_una_rama(self):
        with self.assertRaisesRegex(ValueError, r"y\(x\) = 0"):
            resolver_lineal("y*y' + y**2 = x*y")

    def test_condicion_inicial_lineal_singular_y_valida(self):
        with self.assertRaisesRegex(ValueError, "singularidad"):
            resolver_lineal("y' + (1/x)*y = x", True, 0, 1)

        resultado = resolver_lineal("y' + (1/x)*y = x", True, 1, 1)
        self.assertTrue(resultado["verificada"])
        self.assertEqual(resultado["residuo_original"], 0)
        self.assertEqual(
            sp.simplify(resultado["solucion_particular"].rhs.subs(x, 1) - 1),
            0,
        )
        resultado_singular = resolver_lineal("x*y' + y = x")
        self.assertIn(0, resultado_singular["singularidades_x"])

    def test_graficas_de_metodos_son_matplotlib_y_cortan_singularidades(self):
        figuras = [
            crear_grafica_solucion_metodo(sp.Eq(y, 1 / x), -2, 2),
            crear_grafica_solucion_metodo(
                sp.Eq(y, 1 / sp.sin(x)),
                -5,
                5,
            ),
            crear_grafica_familia_metodo(sp.Eq(y, x + sp.Symbol("C1"))),
            crear_grafica_factor_metodo(sp.exp(x)),
            crear_curvas_nivel_metodo(x**2 + y**2),
        ]
        try:
            for figura in figuras:
                self.assertIsInstance(figura, Figure)
            valores_y = np.asarray(figuras[0].axes[0].lines[0].get_ydata())
            self.assertTrue(np.isnan(valores_y).any())
            self.assertTrue(figuras[0].axes[0].get_title())
            self.assertTrue(figuras[0].axes[0].get_xlabel())
            self.assertTrue(figuras[0].axes[0].get_ylabel())
            periodic_x = np.asarray(figuras[1].axes[0].lines[0].get_xdata())
            periodic_y = np.asarray(figuras[1].axes[0].lines[0].get_ydata())
            for singularidad in (-np.pi, 0, np.pi):
                indice = np.abs(periodic_x - singularidad).argmin()
                self.assertTrue(np.isnan(periodic_y[indice]))
            self.assertGreater(len(figuras[4].axes[0].collections), 0)
        finally:
            for figura in figuras:
                plt.close(figura)

    def test_ecuacion_exacta(self):
        resultado = resolver_exacta("(2*x+y)dx+(x+2*y)dy=0")
        self.assertTrue(resultado["potencial_verificado"])
        self.assertEqual(
            sp.simplify(resultado["potencial"] - (x**2 + x * y + y**2)),
            0,
        )

    def test_no_exacta_y_factor_integrante(self):
        texto = "y*dx + 2*x*dy = 0"
        resultado = resolver_no_exacta(texto)
        self.assertIsNotNone(resultado["factor_integrante"])
        mu = resultado["factor_integrante"]
        self.assertEqual(
            sp.simplify(
                sp.diff(mu * resultado["M"], y)
                - sp.diff(mu * resultado["N"], x)
            ),
            0,
        )

        analisis = analizar_ecuacion(y, 2 * x, "x")
        self.assertTrue(analisis["verificacion"])
        self.assertEqual(
            sp.simplify(analisis["muMy"] - analisis["muNx"]),
            0,
        )

        analisis_y = analizar_ecuacion(1, x + 2 * y, "y")
        self.assertEqual(
            sp.simplify(analisis_y["factor"] - sp.exp(y)),
            0,
        )
        self.assertTrue(analisis_y["verificacion"])
        self.assertEqual(
            sp.simplify(analisis_y["muMy"] - analisis_y["muNx"]),
            0,
        )

    def test_evaluacion_numpy(self):
        solucion = sp.Eq(sp.Function("y")(x), 2 * sp.exp(3 * x))
        valores_x, valores_y = evaluar_solucion(
            solucion, inicio=0, fin=1, cantidad=5
        )
        np.testing.assert_allclose(valores_x, np.linspace(0, 1, 5))
        np.testing.assert_allclose(valores_y, 2 * np.exp(3 * valores_x))

    def test_lotka_volterra_rk4_analisis_y_graficas(self):
        parametros = dict(
            alpha=0.1,
            beta=0.02,
            delta=0.01,
            gamma=0.1,
            presas0=40,
            depredadores0=9,
            tiempo_final=30,
            pasos=600,
        )
        simulacion = simular_lotka_volterra(**parametros)
        self.assertEqual(len(simulacion["tiempo"]), 600)
        self.assertEqual(simulacion["presas"][0], 40)
        self.assertEqual(simulacion["depredadores"][0], 9)
        self.assertTrue(np.all(np.isfinite(simulacion["presas"])))
        self.assertTrue(np.all(np.isfinite(simulacion["depredadores"])))
        self.assertTrue(np.all(simulacion["presas"] >= 0))
        self.assertTrue(np.all(simulacion["depredadores"] >= 0))

        # El punto de coexistencia anula ambas derivadas del sistema.
        presas_equilibrio = parametros["gamma"] / parametros["delta"]
        depredadores_equilibrio = parametros["alpha"] / parametros["beta"]
        derivadas = derivadas_lotka_volterra(
            presas_equilibrio,
            depredadores_equilibrio,
            parametros["alpha"],
            parametros["beta"],
            parametros["delta"],
            parametros["gamma"],
        )
        np.testing.assert_allclose(derivadas, (0, 0), atol=1e-12)

        observaciones = analizar_simulacion(
            simulacion,
            parametros["alpha"],
            parametros["beta"],
            parametros["delta"],
            parametros["gamma"],
        )
        self.assertEqual(len(observaciones), 10)
        self.assertTrue(all(observaciones))
        self.assertIn("aumentó", observaciones[2])
        self.assertIn("máximos locales", observaciones[4])
        grafica_temporal = crear_grafica_lotka_volterra(
            simulacion["tiempo"],
            simulacion["presas"],
            simulacion["depredadores"],
        )
        eje_temporal = grafica_temporal.axes[0]
        self.assertEqual(len(eje_temporal.lines), 2)
        self.assertTrue(eje_temporal.get_title())
        self.assertEqual(eje_temporal.get_xlabel(), "Tiempo (unidades del modelo)")
        self.assertEqual(eje_temporal.get_ylabel(), "Población (individuos)")
        self.assertEqual(
            [linea.get_label() for linea in eje_temporal.lines],
            ["Presas", "Depredadores"],
        )
        np.testing.assert_allclose(
            eje_temporal.lines[0].get_ydata(),
            simulacion["presas"],
        )
        self.assertTrue(eje_temporal.get_legend())

        grafica_fase = crear_plano_fase_lotka(
            simulacion["presas"], simulacion["depredadores"]
        )
        eje_fase = grafica_fase.axes[0]
        self.assertEqual(len(eje_fase.lines), 1)
        self.assertEqual(len(eje_fase.collections), 2)
        self.assertTrue(eje_fase.get_title())
        self.assertEqual(
            eje_fase.get_xlabel(),
            "Población de presas (individuos)",
        )
        self.assertEqual(
            eje_fase.get_ylabel(),
            "Población de depredadores (individuos)",
        )
        self.assertEqual(
            eje_fase.lines[0].get_label(),
            "Trayectoria poblacional",
        )
        self.assertTrue(eje_fase.get_legend())
        figura_comparacion = crear_grafica_comparacion_lotka(
            simulacion,
            simular_lotka_volterra(**{**parametros, "alpha": 0.12}),
            "α × 1.2",
        )
        self.assertEqual(len(figura_comparacion.axes[0].lines), 4)
        self.assertEqual(
            figura_comparacion.axes[0].get_xlabel(),
            "Tiempo (unidades del modelo)",
        )
        self.assertTrue(figura_comparacion.axes[0].get_legend())

    def test_clasificacion_solo_elige_metodos_verificados(self):
        casos = [
            ("dy/dx=3*y", "Variables separables"),
            ("dy/dx + 2*y = x", "Ecuacion lineal"),
            (
                "(2*x+y)dx+(x+2*y)dy=0",
                "Ecuacion exacta",
            ),
            (
                "y*dx+2*x*dy=0",
                "Factor integrante en ecuaciones no exactas",
            ),
            (
                "(x*y+x**2)dx+(x**2+y**2)dy=0",
                "Ecuacion no exacta",
            ),
        ]
        for texto, esperado in casos:
            with self.subTest(texto=texto):
                clasificacion = clasificar_ecuacion(texto)
                self.assertEqual(clasificacion["tipo"], esperado)
                self.assertGreater(clasificacion["confianza"], 0)
                self.assertTrue(clasificacion["explicacion"])

        clasificacion_lineal = clasificar_ecuacion(
            "dy/dx + 2*y = x"
        )
        self.assertEqual(
            clasificacion_lineal["metodo_aplicado"],
            "Factor integrante",
        )
        clasificacion_ambigua = clasificar_ecuacion(
            "dy/dx + y = 4"
        )
        self.assertEqual(
            clasificacion_ambigua["tipo"],
            "Variables separables",
        )
        self.assertEqual(len(clasificacion_ambigua["alternativas"]), 1)
        self.assertIn(
            "También es lineal",
            clasificacion_ambigua["alternativas"][0],
        )
        self.assertEqual(
            clasificar_ecuacion(
                "La población aumenta y luego disminuye."
            )["tipo"],
            "Otro tipo / No identificado",
        )

    def test_validacion_de_parametros_del_modelo(self):
        with self.assertRaises(ValueError):
            simular_lotka_volterra(presas0=-1)
        with self.assertRaises(ValueError):
            simular_lotka_volterra(alpha=float("nan"))
        with self.assertRaises(ValueError):
            simular_lotka_volterra(beta=-0.1)
        with self.assertRaises(ValueError):
            simular_lotka_volterra(beta="no numérico")
        with self.assertRaises(ValueError):
            simular_lotka_volterra(pasos=100.5)
        simulacion_cero = simular_lotka_volterra(presas0=0)
        np.testing.assert_array_equal(simulacion_cero["presas"], 0)
        parametros_cero = dict(alpha=0, beta=0, delta=0, gamma=0)
        simulacion_tasas_cero = simular_lotka_volterra(
            **parametros_cero,
            tiempo_final=1,
            pasos=100,
        )
        self.assertEqual(
            puntos_equilibrio(**parametros_cero)["coexistencia"],
            None,
        )
        self.assertEqual(
            len(
                analizar_simulacion(
                    simulacion_tasas_cero,
                    **parametros_cero,
                )
            ),
            8,
        )

    def test_potenciales_de_los_dos_factores_no_exactos(self):
        resultado_x = analizar_ecuacion(y_factor, 2 * x_factor, "x")
        self.assertEqual(
            sp.simplify(resultado_x["factor"] - 1 / sp.sqrt(x_factor)),
            0,
        )
        potencial_x = _resolver_potencial_factor(resultado_x)
        self.assertTrue(potencial_x["potencial_verificado"])
        self.assertEqual(
            sp.simplify(potencial_x["potencial"] - 2 * y_factor * sp.sqrt(x_factor)),
            0,
        )

        resultado_y = analizar_ecuacion(
            sp.Integer(1),
            x_factor + 2 * y_factor,
            "y",
        )
        self.assertEqual(
            sp.simplify(resultado_y["factor"] - sp.exp(y_factor)),
            0,
        )
        potencial_y = _resolver_potencial_factor(resultado_y)
        self.assertTrue(potencial_y["potencial_verificado"])
        self.assertEqual(
            sp.simplify(
                potencial_y["potencial"]
                - (x_factor + 2 * y_factor - 2) * sp.exp(y_factor)
            ),
            0,
        )

    def test_no_inventa_factor_integrante_si_no_cumple_condicion(self):
        resultado_x = analizar_ecuacion(
            x_factor * y_factor + y_factor**2,
            x_factor**2 + x_factor * y_factor,
            "x",
        )
        resultado_y = analizar_ecuacion(
            x_factor * y_factor + y_factor**2,
            x_factor**2 + x_factor * y_factor,
            "y",
        )
        self.assertIsNone(resultado_x["factor"])
        self.assertIsNone(resultado_y["factor"])
        self.assertIsNotNone(resultado_x["razon"])
        self.assertIsNotNone(resultado_y["razon"])

    def test_tres_entradas_nuevas_por_cada_metodo(self):
        ecuaciones_separables = [
            ("dy/dx=3*y", 0, 2),
            ("y'=x*y", 0, 1),
            ("dy/dx=x/y", 1, 2),
        ]
        for texto, x0, y0 in ecuaciones_separables:
            with self.subTest(metodo="separable", texto=texto):
                resultado = resolver_separable(texto, True, x0, y0)
                self.assertTrue(resultado["verificada"])
                self.assertIsNotNone(resultado["solucion_particular"])

        ecuaciones_lineales = [
            ("y'+2*y=x", 0, 1),
            ("dy/dx-3*y=6", 0, 2),
            ("y'+y=exp(x)", 0, 1),
        ]
        for texto, x0, y0 in ecuaciones_lineales:
            with self.subTest(metodo="lineal", texto=texto):
                resultado = resolver_lineal(texto, True, x0, y0)
                self.assertTrue(resultado["verificada"])
                self.assertEqual(
                    sp.simplify(resultado["solucion_particular"].rhs.subs(x, x0) - y0),
                    0,
                )

        for texto, x0, y0 in ecuaciones_lineales:
            with self.subTest(metodo="factor_integrante_lineal", texto=texto):
                resultado = resolver_lineal(texto, True, x0, y0)
                self.assertTrue(resultado["verificada"])
                self.assertIsNotNone(resultado["factor_integrante"])

        ecuaciones_exactas = [
            "(2*x+y)dx+(x+2*y)dy=0",
            "x dx+y dy=0",
            "(y*cos(x))dx+sin(x)dy=0",
        ]
        for texto in ecuaciones_exactas:
            with self.subTest(metodo="exactas", texto=texto):
                self.assertTrue(resolver_exacta(texto)["potencial_verificado"])

        ecuaciones_no_exactas = [
            "y dx+2*x dy=0",
            "dx+(x+2*y)dy=0",
            "(x*y)dx+(x^2+y^2)dy=0",
        ]
        for texto in ecuaciones_no_exactas:
            with self.subTest(metodo="no_exactas", texto=texto):
                resultado = resolver_no_exacta(texto)
                self.assertNotEqual(
                    sp.simplify(resultado["My"] - resultado["Nx"]),
                    0,
                )
                self.assertIsNotNone(resultado["factor_integrante"])
                self.assertEqual(
                    sp.simplify(
                        sp.diff(
                            resultado["factor_integrante"] * resultado["M"],
                            y,
                        )
                        - sp.diff(
                            resultado["factor_integrante"] * resultado["N"],
                            x,
                        )
                    ),
                    0,
                )

        factores_integrantes = [
            ("y dx+2*x dy=0", "x"),
            ("dx+(x+2*y)dy=0", "y"),
            ("(x*y)dx+(x^2+y^2)dy=0", "y"),
        ]
        for texto, variable in factores_integrantes:
            with self.subTest(metodo="factor_no_exacto", texto=texto):
                M, N = extraer_mn(texto)
                resultado = analizar_ecuacion(M, N, variable)
                self.assertTrue(resultado["verificacion"])
                self.assertIsNotNone(resultado["factor"])

    def test_parser_rechaza_entrada_no_matematica(self):
        self.assertEqual(parsear_expresion("sin(x)^2 + 1"), sp.sin(x) ** 2 + 1)
        with self.assertRaises(ValueError):
            parsear_expresion("__import__('os').system('whoami')")


if __name__ == "__main__":
    unittest.main(verbosity=2)
