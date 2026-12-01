import unittest
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from streamlit.testing.v1 import AppTest


class PruebasInterfazStreamlit(unittest.TestCase):

    def crear_app(self):
        ruta_app = Path(__file__).resolve().parents[1] / "app.py"
        return AppTest.from_file(
            str(ruta_app),
            default_timeout=60
        ).run()

    def navegar(self, app, clave_menu):
        app.button(key=clave_menu).click().run()
        self.assertEqual(len(app.exception), 0)

    def test_tres_entradas_en_cada_metodo_pendiente(self):
        app = self.crear_app()

        paginas = [
            (
                "menu_lineales_primer_orden",
                "ecuacion_lineal_manual",
                "ecuaciones_lineales_resolver",
                "ecuaciones_lineales_resultado",
                [
                    "y' + 2*y = exp(x)",
                    "y' + 3*y = x",
                    "y' - 2*y = x^2",
                ],
            ),
            (
                "menu_factor_integrante",
                "factor_integrante_ecuacion",
                "factor_integrante_resolver",
                "factor_integrante_resultado",
                [
                    "y' + 2*y = exp(x)",
                    "y' + 3*y = x",
                    "y' + x*y = x",
                ],
            ),
            (
                "menu_exactas",
                "ecuaciones_exactas_ecuacion",
                "ecuaciones_exactas_resolver",
                "ecuaciones_exactas_resultado",
                [
                    "(2*x*y+3)dx + (x^2+4*y)dy = 0",
                    "(y+2*x)dx + (x+2*y)dy = 0",
                    "(2*x+y)dx + (x+2*y)dy = 0",
                ],
            ),
            (
                "menu_no_exactas",
                "ecuaciones_no_exactas_ecuacion",
                "ecuaciones_no_exactas_resolver",
                "ecuaciones_no_exactas_resultado",
                [
                    "y dx + 2*x dy = 0",
                    "(x+y)dx + 2*x dy = 0",
                    "(x*y)dx + (x^2+y^2)dy = 0",
                ],
            ),
            (
                "menu_factor_integrante_no_exactas",
                "factor_integrante_no_exactas_ecuacion",
                "factor_integrante_no_exactas_analizar",
                "factor_integrante_no_exactas_resultado",
                [
                    "y dx + 2*x dy = 0",
                    "dx + (x+2*y)dy = 0",
                    "(x*y)dx + (x^2+y^2)dy = 0",
                ],
            ),
        ]

        for menu, key_input, key_button, key_result, equations in paginas:
            self.navegar(app, menu)

            for equation in equations:
                with self.subTest(menu=menu, equation=equation):

                    if menu == "menu_factor_integrante_no_exactas":
                        app.text_input(
                            key=key_input
                        ).set_value(equation).run()
                    else:
                        app.text_area(
                            key=key_input
                        ).set_value(equation).run()

                    app.button(key=key_button).click().run()

                    self.assertEqual(len(app.exception), 0)
                    self.assertEqual(len(app.get("plotly_chart")), 0)

                    result = app.session_state[key_result]
                    self.assertIsNotNone(result)

                    if menu == "menu_lineales_primer_orden":
                        self.assertTrue(result["verificada"])

                    elif menu == "menu_factor_integrante":
                        self.assertTrue(result["verificada"])

                    elif menu == "menu_exactas":
                        self.assertTrue(result["potencial_verificado"])

                    elif menu == "menu_no_exactas":
                        self.assertNotEqual(
                            result["My"],
                            result["Nx"],
                        )

                    else:
                        self.assertTrue(
                            result["x"]["verificacion"]
                            or result["y"]["verificacion"]
                        )

    def test_lineales_muestra_rama_y_advierte_condicion_singular(self):
        app = self.crear_app()
        self.navegar(app, "menu_lineales_primer_orden")

        app.text_area(
            key="ecuacion_lineal_manual"
        ).set_value(
            "y*y' + y**2 = x*y"
        )

        app.button(
            key="ecuaciones_lineales_resolver"
        ).click().run()

        self.assertIn(
            "y(x) = 0",
            app.session_state["ecuaciones_lineales_error"],
        )

        self.assertEqual(len(app.exception), 0)

        app.text_area(
            key="ecuacion_lineal_manual"
        ).set_value(
            "y' + (1/x)*y = x"
        ).run()

        app.checkbox(
            key="ecuaciones_lineales_usar_ci"
        ).check().run()

        app.number_input(
            key="ecuaciones_lineales_x0"
        ).set_value(0)

        app.number_input(
            key="ecuaciones_lineales_y0"
        ).set_value(1)

        app.button(
            key="ecuaciones_lineales_resolver"
        ).click().run()

        self.assertIn(
            "punto inicial",
            app.session_state["ecuaciones_lineales_error"],
        )

        self.assertIn(
            "singularidad",
            app.session_state["ecuaciones_lineales_error"],
        )

        self.assertTrue(
            any(
                "singularidad" in error.value
                for error in app.error
            )
        )

        app.number_input(
            key="ecuaciones_lineales_x0"
        ).set_value(1)

        app.button(
            key="ecuaciones_lineales_resolver"
        ).click().run()

        self.assertIsNone(
            app.session_state["ecuaciones_lineales_error"]
        )

        self.assertTrue(
            app.session_state[
                "ecuaciones_lineales_resultado"
            ]["verificada"]
        )

        app.checkbox(
            key="ecuaciones_lineales_usar_ci"
        ).uncheck().run()

        app.text_area(
            key="ecuacion_lineal_manual"
        ).set_value(
            "x*y' + y = x"
        ).run()

        app.button(
            key="ecuaciones_lineales_resolver"
        ).click().run()

        self.assertIn(
            0,
            app.session_state[
                "ecuaciones_lineales_resultado"
            ]["singularidades_x"],
        )

        self.assertTrue(
            any(
                "por intervalos" in warning.value
                for warning in app.warning
            )
        )

    def test_condiciones_iniciales_rechazan_puntos_fuera_del_dominio(self):
        app = self.crear_app()
        self.navegar(app, "menu_exactas")

        app.text_area(
            key="ecuaciones_exactas_ecuacion"
        ).set_value(
            "1/x dx + 0*dy = 0"
        ).run()

        app.checkbox(
            key="ecuaciones_exactas_usar_ci"
        ).check().run()

        app.number_input(
            key="ecuaciones_exactas_x0"
        ).set_value(0)

        app.number_input(
            key="ecuaciones_exactas_y0"
        ).set_value(1)

        app.button(
            key="ecuaciones_exactas_resolver"
        ).click().run()

        self.assertIn(
            "fuera del dominio",
            app.session_state["ecuaciones_exactas_error"],
        )

        self.navegar(app, "menu_no_exactas")

        app.text_area(
            key="ecuaciones_no_exactas_ecuacion"
        ).set_value(
            "y dx + 2*x dy = 0"
        ).run()

        app.checkbox(
            key="ecuaciones_no_exactas_usar_ci"
        ).check().run()

        app.number_input(
            key="ecuaciones_no_exactas_x0"
        ).set_value(0)

        app.number_input(
            key="ecuaciones_no_exactas_y0"
        ).set_value(1)

        app.button(
            key="ecuaciones_no_exactas_resolver"
        ).click().run()

        self.assertTrue(
            any(
                "fuera del dominio" in warning.value
                for warning in app.warning
            )
        )

        self.assertEqual(len(app.exception), 0)

        self.navegar(app, "menu_factor_integrante_no_exactas")

        app.text_input(
            key="factor_integrante_no_exactas_ecuacion"
        ).set_value(
            "y dx + 2*x dy = 0"
        )

        app.checkbox(
            key="factor_integrante_no_exactas_usar_ci"
        ).check().run()

        app.number_input(
            key="factor_integrante_no_exactas_x0"
        ).set_value(0)

        app.number_input(
            key="factor_integrante_no_exactas_y0"
        ).set_value(1)

        app.button(
            key="factor_integrante_no_exactas_analizar"
        ).click().run()

        self.assertTrue(
            any(
                "fuera del dominio" in warning.value
                or "se anula" in warning.value
                for warning in app.warning
            )
        )

        self.assertEqual(len(app.exception), 0)

    def test_paginas_y_calculadoras_de_los_seis_metodos(self):
        app = self.crear_app()

        paginas = [
            (
                "menu_separables",
                "ecuacion_separable",
                "dy/dx=3*y",
                "separable_resolver",
                "separable_resultado",
            ),
            (
                "menu_lineales_primer_orden",
                "ecuacion_lineal_manual",
                "dy/dx + 2*y = x",
                "ecuaciones_lineales_resolver",
                "ecuaciones_lineales_resultado",
            ),
            (
                "menu_factor_integrante",
                "factor_integrante_ecuacion",
                "dy/dx + 2*y = x",
                "factor_integrante_resolver",
                "factor_integrante_resultado",
            ),
            (
                "menu_exactas",
                "ecuaciones_exactas_ecuacion",
                "(2*x+y)dx+(x+2*y)dy=0",
                "ecuaciones_exactas_resolver",
                "ecuaciones_exactas_resultado",
            ),
        ]

        for menu, clave_texto, texto, clave_boton, clave_resultado in paginas:

            with self.subTest(pagina=menu):
                self.navegar(app, menu)

                if menu == "menu_separables":
                    app.text_input(
                        key=clave_texto
                    ).set_value(texto).run()
                else:
                    app.text_area(
                        key=clave_texto
                    ).set_value(texto).run()

                app.button(key=clave_boton).click().run()

                self.assertEqual(len(app.exception), 0)

                self.assertIsNotNone(
                    app.session_state[clave_resultado]
                )

        self.navegar(app, "menu_no_exactas")

        app.text_area(
            key="ecuaciones_no_exactas_ecuacion"
        ).set_value(
            "y*dx + 2*x*dy = 0"
        ).run()

        app.button(
            key="ecuaciones_no_exactas_resolver"
        ).click().run()

        self.assertEqual(len(app.exception), 0)

        self.assertIsNotNone(
            app.session_state["ecuaciones_no_exactas_resultado"]
        )

        self.navegar(app, "menu_factor_integrante_no_exactas")

        app.text_input(
            key="factor_integrante_no_exactas_ecuacion"
        ).set_value(
            "y*dx + 2*x*dy = 0"
        )

        app.button(
            key="factor_integrante_no_exactas_analizar"
        ).click().run()

        self.assertEqual(len(app.exception), 0)

        resultado = app.session_state[
            "factor_integrante_no_exactas_resultado"
        ]

        self.assertTrue(resultado["x"]["verificacion"])
        self.assertIsNotNone(resultado["x"]["factor"])

    def test_pizarra_carga_ejemplo_previsualiza_y_acepta_teclado(self):
        app = self.crear_app()
        self.navegar(app, "menu_separables")

        # La pizarra de separables no tiene lista de ejemplos: se escribe
        # o se pega la ecuación directamente.
        self.assertEqual(
            [s.key for s in app.selectbox if s.key == "separable_ejemplo"],
            [],
        )

        app.text_input(
            key="ecuacion_separable"
        ).set_value("dy/dx = x/y").run()

        self.assertEqual(
            app.text_input(
                key="ecuacion_separable"
            ).value,
            "dy/dx = x/y",
        )

        self.assertGreaterEqual(
            len(app.get("latex")),
            1
        )

        app.button(
            key="separable_EDO_0"
        ).click().run()

        self.assertTrue(
            app.text_input(
                key="ecuacion_separable"
            ).value.endswith("dy/dx")
        )

    def test_condicion_adicional_en_ecuacion_exacta(self):
        app = self.crear_app()
        self.navegar(app, "menu_exactas")

        app.text_area(
            key="ecuaciones_exactas_ecuacion"
        ).set_value(
            "x dx + y dy = 0"
        ).run()

        app.checkbox(
            key="ecuaciones_exactas_usar_ci"
        ).check().run()

        app.number_input(
            key="ecuaciones_exactas_x0"
        ).set_value(3)

        app.number_input(
            key="ecuaciones_exactas_y0"
        ).set_value(4)

        app.button(
            key="ecuaciones_exactas_resolver"
        ).click().run()

        self.assertEqual(len(app.exception), 0)

        self.assertIsNotNone(
            app.session_state["ecuaciones_exactas_resultado"]
        )

        self.assertTrue(
            any(
                "25" in elemento.value
                for elemento in app.get("latex")
            )
        )

    def test_condicion_adicional_con_factor_integrante_no_exacto(self):
        app = self.crear_app()
        self.navegar(app, "menu_factor_integrante_no_exactas")

        app.text_input(
            key="factor_integrante_no_exactas_ecuacion"
        ).set_value(
            "y dx + 2*x dy = 0"
        )

        app.checkbox(
            key="factor_integrante_no_exactas_usar_ci"
        ).check().run()

        app.number_input(
            key="factor_integrante_no_exactas_x0"
        ).set_value(4)

        app.number_input(
            key="factor_integrante_no_exactas_y0"
        ).set_value(1)

        app.button(
            key="factor_integrante_no_exactas_analizar"
        ).click().run()

        self.assertEqual(len(app.exception), 0)

        self.assertTrue(
            app.session_state[
                "factor_integrante_no_exactas_resultado"
            ]["x"]["verificacion"]
        )

        self.assertTrue(
            any(
                "4" in elemento.value
                for elemento in app.get("latex")
            )
        )

    def test_modelo_tabla_graficas_csv_y_escenarios(self):
        app = self.crear_app()
        self.navegar(app, "menu_lotka")

        valores = {
            "lotka_alpha": 0.5,
            "lotka_beta": 0.01,
            "lotka_delta": 0.005,
            "lotka_gamma": 0.3,
            "lotka_presas0": 40.0,
            "lotka_depredadores0": 9.0,
            "lotka_tiempo": 20.0,
        }

        for clave, valor in valores.items():
            app.number_input(key=clave).set_value(valor)

        next(
            boton
            for boton in app.button
            if boton.label.startswith("SIMULAR LOTKA")
        ).click().run()

        self.assertEqual(len(app.exception), 0)

        simulacion = app.session_state["lotka_simulacion"]

        self.assertEqual(simulacion["tiempo"][-1], 20.0)
        self.assertEqual(simulacion["presas"][0], 40.0)
        self.assertEqual(simulacion["depredadores"][0], 9.0)

        self.assertTrue(
            np.all(np.isfinite(simulacion["presas"]))
        )

        self.assertTrue(
            np.all(np.isfinite(simulacion["depredadores"]))
        )

        # 1 ilustración del modelo (una sola vez) + 4 gráficas de Matplotlib:
        # presas, depredadores, ambas poblaciones y plano de fase.
        self.assertEqual(len(app.get("image")), 5)
        self.assertEqual(len(app.get("plotly_chart")), 0)
        # Resumen de poblaciones y tabla completa.
        self.assertEqual(len(app.dataframe), 2)

        tabla = app.dataframe[1].value

        self.assertEqual(
            list(tabla.columns),
            [
                "Tiempo",
                "Población de presas",
                "Población de depredadores",
            ],
        )

        np.testing.assert_allclose(
            tabla["Población de presas"],
            simulacion["presas"]
        )

        np.testing.assert_allclose(
            tabla["Población de depredadores"],
            simulacion["depredadores"]
        )

        self.assertEqual(len(app.get("download_button")), 1)

        next(
            boton
            for boton in app.button
            if boton.label.startswith("CALCULAR Y COMPARAR")
        ).click().run()

        self.assertEqual(len(app.exception), 0)

        escenario = app.session_state["lotka_escenario_alternativo"]

        self.assertIsNotNone(escenario)

        self.assertEqual(
            len(escenario["tiempo"]),
            len(simulacion["tiempo"])
        )

        self.assertAlmostEqual(
            escenario["parametros"]["alpha"],
            0.75
        )

        self.assertFalse(
            np.allclose(
                escenario["presas"],
                simulacion["presas"]
            )
        )

    def test_lotka_estructura_ejemplos_y_escenarios(self):
        app = self.crear_app()
        self.navegar(app, "menu_lotka")

        encabezados = [h.value for h in app.header]
        self.assertEqual(
            encabezados,
            [
                "A. ¿Qué es el modelo Lotka-Volterra?",
                "B. Formulación matemática",
                "C. Pizarra del modelo y parámetros",
            ],
        )
        subtitulos = [h.value for h in app.subheader]
        self.assertIn("Ejemplos resueltos paso a paso", subtitulos)
        # La imagen aparece una sola vez, antes de simular.
        self.assertEqual(len(app.get("image")), 1)

        next(
            boton
            for boton in app.button
            if boton.label.startswith("SIMULAR LOTKA")
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        encabezados = [h.value for h in app.header]
        self.assertEqual(
            encabezados[3:],
            [
                "D. Resultados de la simulación",
                "E. Tabla de resultados",
                "F. Análisis de resultados",
            ],
        )
        textos = " ".join(m.value for m in app.markdown)
        # Un recuadro «¿Qué observamos?» por cada una de las 4 gráficas.
        self.assertEqual(textos.count("¿Qué observamos en esta gráfica?"), 4)

        # Datos inválidos: no se simula y se explica el motivo.
        app.number_input(key="lotka_beta").set_value(0.0)
        next(
            boton
            for boton in app.button
            if boton.label.startswith("SIMULAR LOTKA")
        ).click().run()
        self.assertIsNone(app.session_state["lotka_simulacion"])
        self.assertTrue(any("β debe ser" in e.value for e in app.error))
        app.number_input(key="lotka_beta").set_value(0.02)
        next(
            boton
            for boton in app.button
            if boton.label.startswith("SIMULAR LOTKA")
        ).click().run()

        app.number_input(key="lotka_alt_gamma").set_value(0.2)
        next(
            boton
            for boton in app.button
            if boton.label.startswith("CALCULAR Y COMPARAR")
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertAlmostEqual(
            app.session_state["lotka_escenario_alternativo"]
            ["parametros"]["gamma"],
            0.2,
        )

    def test_lotka_pizarra_de_ecuaciones(self):
        app = self.crear_app()
        self.navegar(app, "menu_lotka")

        # Ecuaciones válidas: se identifican los parámetros, se desarrolla
        # el procedimiento y se simula.
        app.text_input(key="lotka_ec_presas").set_value(
            "dx/dt = 0.5*x - 0.01*x*y")
        app.text_input(key="lotka_ec_depredadores").set_value(
            "0.005*x*y - 0.3*y")
        app.button(key="lotka_ec_resolver").click().run()

        self.assertEqual(len(app.exception), 0)
        simulacion = app.session_state["lotka_simulacion"]
        self.assertIsNotNone(simulacion)
        self.assertAlmostEqual(simulacion["parametros"]["alpha"], 0.5)
        self.assertAlmostEqual(simulacion["parametros"]["gamma"], 0.3)
        analisis = app.session_state["lotka_analisis"]
        self.assertEqual(analisis["equilibrios"][-1], (60, 50))
        self.assertEqual(analisis["derivada_conservada"], 0)
        textos = " ".join(m.value for m in app.markdown)
        for paso in ("Paso 1. Sistema ingresado",
                     "Paso 2. Identificación de los parámetros",
                     "Paso 4. Puntos de equilibrio",
                     "Paso 6. Estabilidad de cada equilibrio",
                     "Paso 7. Cantidad conservada",
                     "Paso 8. Primer paso de Runge-Kutta 4"):
            self.assertIn(paso, textos)
        self.assertIn("D. Resultados de la simulación",
                      [h.value for h in app.header])

        # Ecuación que no es del modelo: se explica y no se simula.
        app.text_input(key="lotka_ec_presas").set_value(
            "0.5*x - 0.01*x*y + x**2")
        app.button(key="lotka_ec_resolver").click().run()
        self.assertIsNone(app.session_state["lotka_simulacion"])
        self.assertTrue(any("no pertenecen al modelo" in e.value
                            for e in app.error))

        # Signo incorrecto.
        app.text_input(key="lotka_ec_presas").set_value("0.5*x + 0.01*x*y")
        app.button(key="lotka_ec_resolver").click().run()
        self.assertTrue(any("β" in e.value for e in app.error))


if __name__ == "__main__":
    unittest.main(verbosity=2)