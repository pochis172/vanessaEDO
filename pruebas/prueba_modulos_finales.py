"""
Pruebas de la fase B (estructura didáctica y módulos de herramientas).

Cubren:
- Contenido A/B/C completo para los seis métodos.
- Ejemplos resueltos calculados por los motores (sección D).
- Calculadora simbólica del módulo SymPy.
- Euler/RK4 y validación numérica del módulo NumPy.
- Escritura de √x en el analizador.
- Estructura uniforme de las páginas (pruebas de interfaz).

Ejecutar con:  python -m pruebas.prueba_modulos_finales
"""

import unittest
from pathlib import Path

import numpy as np
import sympy as sp
from streamlit.testing.v1 import AppTest

from src.core.parser import parsear_expresion, x, y
from src.metodos.ecuaciones_separables import (
    TIPOS_SEPARABLES,
    interpretar_solucion,
)
from src.metodos.variables_separables import resolver_separable
from src.ui import contenido_metodos as contenido
from src.ui.modulo_numpy import numpy_en_cada_modulo
from src.ui.modulo_sympy import (
    aplicaciones_reales,
    comparacion_sympy_numpy,
    sympy_en_cada_modulo,
)
from src.modelos.lotka_volterra import simular_lotka_volterra
from src.ui.pagina_lotka_volterra import (
    ejemplo_numerico,
    equilibrios_simbolicos,
    interpretar_simulacion,
    validar_parametros,
)
from src.ui.ejemplos_metodos import (
    pasos_exacta,
    pasos_lineal,
    pasos_no_exacta,
    pasos_separable,
    tabla_de_valores,
)
from src.ui.modulo_numpy import euler, rk4, validar_numericamente
from src.ui.modulo_sympy import operar


METODOS = {
    "separables": contenido.SEPARABLES,
    "lineales": contenido.LINEALES,
    "factor_integrante": contenido.FACTOR_INTEGRANTE,
    "exactas": contenido.EXACTAS,
    "no_exactas": contenido.NO_EXACTAS,
    "fi_no_exactas": contenido.FACTOR_INTEGRANTE_NO_EXACTAS,
}


class PruebasContenido(unittest.TestCase):

    def test_cada_metodo_tiene_secciones_a_b_c(self):
        for nombre, datos in METODOS.items():
            with self.subTest(metodo=nombre):
                self.assertTrue(datos["que_es"])
                self.assertGreaterEqual(len(datos["pasos"]), 4)
                self.assertGreaterEqual(len(datos["formulas"]), 3)

    def test_cada_formula_tiene_nombre_simbolos_cuando_y_como(self):
        for nombre, datos in METODOS.items():
            for formula in datos["formulas"]:
                with self.subTest(metodo=nombre, formula=formula["nombre"]):
                    self.assertTrue(formula["latex"])
                    self.assertTrue(formula["simbolos"])
                    self.assertTrue(formula["cuando"])
                    self.assertTrue(formula["como"])


class PruebasEjemplosResueltos(unittest.TestCase):

    def test_separable_xy(self):
        d = pasos_separable("dy/dx = x*y", 0, 1)
        self.assertEqual(d["particular"].rhs, sp.exp(x**2 / 2))
        self.assertEqual(d["integral_y"], sp.log(sp.Abs(y)))
        self.assertEqual(d["residuo"], 0)
        self.assertTrue(d["verificada"])

    def test_lineal_y_mas_2y_igual_x(self):
        d = pasos_lineal("dy/dx + 2*y = x", 0, 1)
        self.assertEqual(d["mu"], sp.exp(2 * x))
        self.assertEqual(d["constante"], sp.Rational(5, 4))
        self.assertTrue(d["verificada"])

    def test_factor_integrante_y_mas_2xy_igual_x(self):
        d = pasos_lineal("dy/dx + 2*x*y = x", 0, 1)
        self.assertEqual(d["mu"], sp.exp(x**2))
        self.assertEqual(
            sp.simplify(d["particular"].rhs - (sp.Rational(1, 2) + sp.exp(-x**2) / 2)),
            0,
        )
        self.assertEqual(sp.simplify(sp.diff(d["mu"], x) - d["P"] * d["mu"]), 0)

    def test_exacta_siete_pasos(self):
        d = pasos_exacta("(2*x+y)dx + (x+2*y)dy = 0")
        self.assertEqual(d["My"], d["Nx"])
        self.assertEqual(d["g_prima"], 2 * y)
        self.assertEqual(d["potencial_expandido"], x**2 + x * y + y**2)
        self.assertTrue(d["verificada"])

    def test_exacta_rechaza_ecuacion_no_exacta(self):
        with self.assertRaises(ValueError):
            pasos_exacta("y dx + 2*x dy = 0")

    def test_no_exacta_detecta_y_propone_factor(self):
        d = pasos_no_exacta("y dx + 2*x dy = 0")
        self.assertFalse(d["es_exacta"])
        self.assertEqual(d["diferencia"], -1)
        self.assertTrue(d["cociente_x_solo_x"])

    def test_tabla_de_valores_con_numpy(self):
        d = pasos_lineal("dy/dx + 2*y = x", 0, 1)
        tabla = tabla_de_valores(d["particular"], 0, 2, cantidad=5)
        self.assertEqual(len(tabla), 5)
        self.assertAlmostEqual(tabla["y(x)"].iloc[0], 1.0)


class PruebasModuloSympy(unittest.TestCase):

    def test_operaciones(self):
        self.assertEqual(
            operar("x^2*sin(x)", "Derivar")["resultado"],
            x**2 * sp.cos(x) + 2 * x * sp.sin(x),
        )
        self.assertTrue(operar("x*exp(2*x)", "Integrar")["comprobacion"])
        self.assertEqual(operar("sin(x)^2+cos(x)^2", "Simplificar")["resultado"], 1)
        self.assertEqual(
            operar("x^2-5*x+6", "Resolver (expresión = 0)")["resultado"], [2, 3]
        )

    def test_derivada_parcial_respecto_de_y(self):
        self.assertEqual(operar("x*y^2", "Derivar", "y")["resultado"], 2 * x * y)

    def test_entradas_invalidas(self):
        for texto in ("", "x = 2", "import os"):
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    operar(texto, "Derivar")


class PruebasModuloNumpy(unittest.TestCase):

    def test_euler_y_rk4_en_y_igual_y(self):
        f = lambda xv, yv: yv  # noqa: E731
        _, ye = euler(f, 0.0, 1.0, 1.0, 100)
        _, yr = rk4(f, 0.0, 1.0, 1.0, 100)
        self.assertAlmostEqual(yr[-1], np.e, places=8)
        self.assertLess(abs(ye[-1] - np.e), 0.02)

    def test_ordenes_observados(self):
        r = validar_numericamente("-2*y + x", 0.0, 1.0, 3.0, 40)
        self.assertAlmostEqual(r["orden_euler"], 1.0, delta=0.2)
        self.assertAlmostEqual(r["orden_rk4"], 4.0, delta=0.3)
        self.assertLess(r["error_rk4"], r["error_euler"])

    def test_intervalo_invalido(self):
        with self.assertRaises(ValueError):
            validar_numericamente("x*y", 1.0, 1.0, 0.0, 10)


class PruebasAnalizador(unittest.TestCase):

    def test_raiz_sin_parentesis(self):
        self.assertEqual(parsear_expresion("√x"), sp.sqrt(x))
        self.assertEqual(parsear_expresion("2√x"), 2 * sp.sqrt(x))


class PruebasModulosRediseñados(unittest.TestCase):

    def test_separables_prefiere_ramas_reales(self):
        r = resolver_separable("dy/dx = x^2/y^3", False, 0, 1)
        self.assertTrue(r["soluciones_generales"])
        self.assertFalse(
            any(rama.rhs.has(sp.I) for rama in r["soluciones_generales"])
        )

    def test_separables_varios_tipos(self):
        for texto in (
            "dy/dx = e^(x+y)",
            "x dx + y dy = 0",
            "dy/dx = (1+y^2)/(1+x^2)",
            "dy/dx = y*(1-y)",
            "dy/dx = 3*x^2",
        ):
            with self.subTest(ecuacion=texto):
                self.assertTrue(
                    resolver_separable(texto, False, 0, 1)["verificada"]
                )

    def test_interpretacion_de_la_grafica(self):
        con_ci = interpretar_solucion(
            resolver_separable("dy/dx = x/y", True, 0, -2)
        )
        texto = " ".join(con_ci)
        self.assertIn("(0, -2)", texto)
        self.assertIn("mínimo", texto)

        sin_ci = " ".join(interpretar_solucion(
            resolver_separable("dy/dx = y*(1-y)", False, 0, 1)
        ))
        self.assertIn("familia", sin_ci)
        self.assertIn("y = 0", sin_ci)
        self.assertIn("y = 1", sin_ci)

    def test_tipos_de_separables_tienen_ejemplo_resoluble(self):
        for nombre, tipo in TIPOS_SEPARABLES.items():
            with self.subTest(tipo=nombre):
                self.assertTrue(
                    resolver_separable(tipo["ejemplo"], False, 0, 1)
                    ["verificada"]
                )

    def test_formulario_de_separables_es_el_del_cronograma(self):
        nombres = [f["nombre"] for f in contenido.SEPARABLES["formulas"]]
        self.assertEqual(len(nombres), 3)
        for metodo in METODOS.values():
            self.assertTrue(metodo["aplicaciones"])
            self.assertTrue(metodo["explicacion"])
            self.assertNotIn("forma", metodo)

    def test_explicaciones_de_lotka_dependen_de_la_simulacion(self):
        base = simular_lotka_volterra(
            alpha=0.1, beta=0.02, delta=0.01, gamma=0.1,
            presas0=40, depredadores0=9, tiempo_final=200, pasos=1200,
        )
        otra = simular_lotka_volterra(
            alpha=0.5, beta=0.01, delta=0.005, gamma=0.3,
            presas0=40, depredadores0=9, tiempo_final=60, pasos=1200,
        )
        lectura_base = interpretar_simulacion(base)
        lectura_otra = interpretar_simulacion(otra)

        self.assertNotEqual(lectura_base["presas"], lectura_otra["presas"])
        self.assertIn("x* = γ/δ = 10", " ".join(lectura_base["presas"]))
        self.assertIn("y* = α/β = 50", " ".join(lectura_otra["depredadores"]))
        self.assertAlmostEqual(lectura_base["periodo"], 83.1, delta=0.5)
        # En el máximo de presas dx/dt = 0, así que y vale α/β = 5.
        self.assertIn("cuando había 4.9", lectura_base["presas"][2])
        self.assertIn("cerrada", lectura_base["fase"][3])
        self.assertIn("contrario a las agujas", lectura_base["fase"][1])

    def test_validacion_de_parametros_de_lotka(self):
        self.assertEqual(
            validar_parametros(0.1, 0.02, 0.01, 0.1, 40, 9, 200, 1200), []
        )
        errores = validar_parametros(0, 0.02, 0.01, 0.1, 40, 0, 200, 1200)
        self.assertEqual(len(errores), 2)
        self.assertEqual(
            len(validar_parametros(0.1, 0.02, 0.01, 0.1, 40, 9, 2000, 100)), 1
        )

    def test_ejemplo_numerico_de_lotka(self):
        d = ejemplo_numerico()
        self.assertAlmostEqual(d["dP"], 0.1 * 40 - 0.02 * 40 * 9)
        self.assertAlmostEqual(d["dD"], 0.01 * 40 * 9 - 0.1 * 9)
        self.assertEqual(d["equilibrio"], (10.0, 5.0))
        self.assertAlmostEqual(d["euler"][0], 39.68)

    def test_comparacion_y_aplicaciones_de_sympy(self):
        filas = comparacion_sympy_numpy()
        self.assertEqual(filas[1]["sympy_texto"], "1/3")
        self.assertLess(filas[0]["error"], 1e-12)
        areas = [a["area"] for a in aplicaciones_reales()]
        self.assertEqual(areas, ["Física", "Ingeniería", "Economía", "Medicina"])

    def test_equilibrios_lotka_con_sympy(self):
        alpha, beta, delta, gamma = sp.symbols(
            "alpha beta delta gamma", positive=True
        )
        soluciones = equilibrios_simbolicos()["soluciones"]
        self.assertIn((0, 0), soluciones)
        self.assertIn((gamma / delta, alpha / beta), soluciones)

    def test_sympy_y_numpy_en_cada_modulo(self):
        sympy_pasos = sympy_en_cada_modulo()
        self.assertGreaterEqual(len(sympy_pasos), 7)
        self.assertTrue(all(p["resultado"] for p in sympy_pasos))

        numpy_pasos = numpy_en_cada_modulo()
        self.assertGreaterEqual(len(numpy_pasos), 5)
        self.assertEqual(
            numpy_pasos[0]["resultado"],
            np.array2string(np.exp(np.linspace(0, 2, 5) ** 2 / 2), precision=4),
        )


class PruebasInterfaz(unittest.TestCase):

    def crear_app(self):
        ruta = Path(__file__).resolve().parents[1] / "app.py"
        return AppTest.from_file(str(ruta), default_timeout=120).run()

    def test_estructura_uniforme_en_los_seis_metodos(self):
        app = self.crear_app()
        esperados = [
            "¿Qué es?",
            "¿Cómo funciona?",
            "¿Para qué sirve en la vida real?",
            "Formulario matemático",
            "Ejemplo resuelto paso a paso",
            "Práctica con retroalimentación",
            "Pizarra matemática",
        ]

        for clave in (
            "menu_separables",
            "menu_lineales_primer_orden",
            "menu_factor_integrante",
            "menu_exactas",
            "menu_no_exactas",
            "menu_factor_integrante_no_exactas",
        ):
            with self.subTest(pagina=clave):
                app.button(key=clave).click().run()
                self.assertEqual(len(app.exception), 0)
                encabezados = [h.value for h in app.header]
                self.assertEqual(encabezados[:7], esperados)
                self.assertEqual(len(app.get("plotly_chart")), 0)
                # Sin el índice «A. … · B. …» ni letras en los títulos.
                self.assertFalse(
                    any(c.value.startswith("A. ") for c in app.caption)
                )

    def test_pizarras_ponen_los_ejemplos_debajo_del_campo(self):
        """
        En los métodos con lista de ejemplos, la lista va justo después
        del campo de escritura y antes del teclado matemático.
        """
        carpeta = Path(__file__).resolve().parents[1] / "src" / "metodos"

        for archivo in (
            "ecuaciones_lineales.py",
            "factor_integrante.py",
            "ecuaciones_exactas.py",
            "ecuaciones_no_exactas.py",
        ):
            with self.subTest(archivo=archivo):
                codigo = (carpeta / archivo).read_text(encoding="utf-8")
                campo = codigo.index("st.text_area(")
                lista = codigo.index("st.selectbox(", campo)
                teclado = codigo.index('st.expander("Teclado matemático"')
                self.assertLess(campo, lista)
                self.assertLess(lista, teclado)

        pizarra = (
            Path(__file__).resolve().parents[1] / "src" / "ui" / "pizarra.py"
        ).read_text(encoding="utf-8")
        inicio = pizarra.index("def mostrar_pizarra_matematica(")
        self.assertLess(
            pizarra.index("st.text_input(", inicio),
            pizarra.index("st.selectbox(", inicio),
        )

    def test_separables_sin_ejemplos_y_con_tipos(self):
        app = self.crear_app()
        app.button(key="menu_separables").click().run()

        claves_select = [s.key for s in app.selectbox]
        self.assertNotIn("separable_ejemplo", claves_select)
        self.assertIn("separable_tipo", claves_select)

        # Al elegir un tipo aparece su ejemplo resuelto paso a paso.
        app.selectbox(key="separable_tipo").select(
            "4. Autónoma: solo depende de y"
        ).run()
        self.assertEqual(len(app.exception), 0)
        textos = " ".join(m.value for m in app.markdown)
        self.assertIn("Ejemplo resuelto paso a paso", textos)
        self.assertIn("Paso 2. Identificar f(x) y g(y)", textos)

    def test_orden_de_la_pizarra_de_separables(self):
        """Campo → tipos de ecuaciones → teclado → vista previa → condición."""
        codigo = (
            Path(__file__).resolve().parents[1] / "src" / "ui" / "pizarra.py"
        ).read_text(encoding="utf-8")
        inicio = codigo.index("def mostrar_pizarra_matematica(")
        orden = [
            codigo.index("st.text_input(", inicio),
            codigo.index("contenido_bajo_campo()", inicio),
            codigo.index("_mostrar_teclado(", inicio),
            codigo.index("mostrar_vista_previa_matematica(texto, modulo)", inicio),
        ]
        self.assertEqual(orden, sorted(orden))

    def test_notificacion_si_o_no_corresponde_al_modulo(self):
        from src.core.verificacion import verificar_para_modulo
        casos = [
            ("separables", "dy/dx = k*y", True),
            ("separables", "y' + 2y = x", False),
            ("lineales", "y' + 2y = 3,5", True),
            ("lineales", "dy/dx = y^2", False),
            ("factor", "y' + y = x", True),
            ("exactas", "(2x+y)dx + (x+2y)dy = 0", True),
            ("exactas", "y dx + 2x dy = 0", False),
            ("no_exactas", "y dx + 2x dy = 0", True),
            ("factor_no_exactas", "x*y*dx + (x^2+y^2)*dy = 0", True),
            ("factor_no_exactas", "(x^2+y)dx + (x*y^3+1)dy = 0", False),
        ]
        for modulo, ecuacion, esperado in casos:
            with self.subTest(modulo=modulo, ecuacion=ecuacion):
                self.assertIs(verificar_para_modulo(ecuacion, modulo)[0], esperado)
        # Una entrada que no es ecuación nunca hace fallar la verificación.
        self.assertIsNone(verificar_para_modulo("hola", "separables")[0])

    def test_entradas_con_constantes_y_signos_diversos(self):
        from src.core.parser import parsear_expresion
        k = sp.Symbol("k", real=True)
        self.assertEqual(parsear_expresion("2kxy"), 2 * k * x * y)
        self.assertEqual(parsear_expresion("3,5x"), sp.Float(3.5) * x)
        self.assertEqual(parsear_expresion("2πx"), 2 * sp.pi * x)
        self.assertEqual(parsear_expresion("|x|"), sp.Abs(x))
        resultado = resolver_separable("dy/dx = k*y")
        self.assertEqual(
            sp.simplify(resultado["solucion_general"].rhs.diff(x)
                        - k * resultado["solucion_general"].rhs), 0)
        with self.assertRaisesRegex(ValueError, "segundo orden"):
            resolver_separable("y'' + y = 0")

    def test_introduccion_ejemplo_ilustrado(self):
        from src.ui.introduccion import ejemplo_ilustrado
        datos = ejemplo_ilustrado()
        self.assertTrue(datos["verifica"])
        self.assertEqual(datos["integral_derecha"], x**2)
        # y = x² + C evaluada con NumPy para C = 2 en x = 1 vale 3.
        indice = list(datos["xs"]).index(1.0)
        self.assertAlmostEqual(datos["curvas"][2][indice], 3.0)

    def test_motores_de_los_metodos_son_independientes(self):
        """Ningún motor importa el motor de otro método."""
        import ast
        raiz = Path(__file__).resolve().parents[1] / "src" / "metodos"
        motores = {
            "variables_separables", "lineales", "motor_factor_integrante",
            "exactas", "no_exactas", "motor_factor_integrante_no_exactas",
        }
        for motor in motores:
            arbol = ast.parse((raiz / f"{motor}.py").read_text(encoding="utf-8"))
            importados = {
                n.module.split(".")[-1] for n in ast.walk(arbol)
                if isinstance(n, ast.ImportFrom) and n.module
                and n.module.startswith("src.metodos")
            }
            with self.subTest(motor=motor):
                self.assertEqual(importados & (motores - {motor}), set())

    def test_reglas_de_sympy_en_la_calculadora(self):
        integral = operar("x**2", "Integrar")
        descripciones = " ".join(p[0] for p in integral["pasos"])
        self.assertIn("Regla de la potencia", descripciones)
        self.assertIn("n = 2", descripciones)
        self.assertEqual(integral["resultado"], x**3 / 3)
        partes = " ".join(p[0] for p in operar("x*exp(2*x)", "Integrar")["pasos"])
        self.assertIn("Integración por partes", partes)
        derivada = " ".join(p[0] for p in operar("sin(x^2)", "Derivar")["pasos"])
        self.assertIn("regla de la cadena", derivada)

    def test_calculadora_de_matrices(self):
        from src.ui.modulo_numpy import OPERACIONES_MATRICES as O, operar_matrices
        import numpy as np
        np.testing.assert_allclose(
            operar_matrices("1, 2; 3, 4", "5, 6; 7, 8", O[2])["resultado"],
            [[19, 22], [43, 50]])
        np.testing.assert_allclose(
            operar_matrices("2, 1; 1, 3", "5; 10", O[6])["resultado"], [[1], [3]])
        inversa = operar_matrices("2, 0, 1; 1, 3, 2; 1, 1, 2", "", O[5])["resultado"]
        np.testing.assert_allclose(
            np.array([[2, 0, 1], [1, 3, 2], [1, 1, 2]]) @ inversa, np.eye(3), atol=1e-12)
        for a, b, operacion in (("1, 2; 2, 4", "", O[5]), ("1, 2, 3", "1; 2", O[2]),
                                ("1, 2; 3", "", O[3]), ("a, 2", "", O[3])):
            with self.subTest(a=a, operacion=operacion):
                with self.assertRaises(ValueError):
                    operar_matrices(a, b, operacion)

    def test_modulos_sympy_y_numpy_sin_pestanas_ni_preguntas(self):
        app = self.crear_app()

        for clave in ("menu_sympy", "menu_numpy"):
            with self.subTest(pagina=clave):
                app.button(key=clave).click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.tabs), 0)
                encabezados = [h.value for h in app.header]
                self.assertNotIn("Preguntas para la exposición", encabezados)
                self.assertGreaterEqual(len(encabezados), 8)

        app.button(key="menu_sympy").click().run()
        self.assertEqual(
            [h.value for h in app.header],
            [
                "1. ¿Qué es SymPy?",
                "2. ¿Para qué sirve?",
                "3. ¿Cómo funciona?",
                "4. Operaciones simbólicas",
                "5. Formulario y explicación de funciones",
                "6. Ejemplos resueltos",
                "7. Calculadora simbólica",
                "8. Resultados paso a paso",
            ],
        )

    def test_estructura_y_calculadora_numpy(self):
        app = self.crear_app()
        app.button(key="menu_numpy").click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(
            [h.value for h in app.header],
            [
                "1. ¿Qué es NumPy?",
                "2. ¿Para qué sirve?",
                "3. ¿Cómo funciona?",
                "4. Arreglos y vectores",
                "5. Operaciones matemáticas",
                "6. Funciones matemáticas",
                "7. Evaluación numérica",
                "8. Tablas",
                "9. Gráficas",
                "10. Aplicaciones en ecuaciones diferenciales",
                "11. Calculadora numérica interactiva",
            ],
        )

        app.selectbox(key="numpy_ejemplo").select("Datos: notas de un curso").run()
        app.button(key="numpy_estadistica_boton").click().run()
        self.assertEqual(len(app.exception), 0)
        clase, r = app.session_state["numpy_calc_resultado"]
        self.assertEqual(clase, "estadistica")
        self.assertAlmostEqual(r["media"], 3.85)

        app.selectbox(key="numpy_ejemplo").select(
            "Vectores: fuerzas (3, 4, 0) y (1, 2, 2)"
        ).run()
        app.button(key="numpy_vectores_boton").click().run()
        clase, r = app.session_state["numpy_calc_resultado"]
        self.assertEqual(r["producto_punto"], 11.0)

    def test_pizarra_sympy_con_ejemplos_y_pasos(self):
        app = self.crear_app()
        app.button(key="menu_sympy").click().run()
        app.selectbox(key="sympy_calc_ejemplo").select(
            "Factorizar: x² − 5x + 6"
        ).run()
        self.assertEqual(
            app.session_state["sympy_calc_expresion"], "x^2 - 5*x + 6"
        )
        self.assertEqual(app.session_state["sympy_calc_operacion"], "Factorizar")
        app.button(key="sympy_calc_boton").click().run()

        self.assertEqual(len(app.exception), 0)
        r = app.session_state["sympy_calc_resultado"]
        self.assertEqual(r["resultado"], (x - 3) * (x - 2))
        self.assertTrue(r["comprobacion"])
        self.assertGreaterEqual(len(r["pasos"]), 3)

        app.selectbox(key="sympy_calc_ejemplo").select(
            "Sustituir x = 2 en x³ − 4x"
        ).run()
        app.button(key="sympy_calc_boton").click().run()
        self.assertEqual(app.session_state["sympy_calc_resultado"]["resultado"], 0)

    def test_identidad_una_sola_vez_en_el_panel_lateral(self):
        app = self.crear_app()
        for clave in ("menu_inicio", "menu_separables", "menu_lotka",
                      "menu_ayuda", "menu_acerca"):
            with self.subTest(pagina=clave):
                app.button(key=clave).click().run()
                lateral = " ".join(
                    str(h.proto) for h in app.sidebar.get("html")
                )
                principal = " ".join(
                    str(h.proto) for h in app.main.get("html")
                )
                self.assertEqual(lateral.count("identidad-vanessaedo"), 1)
                self.assertIn(
                    "Herramienta educativa para el estudio de las "
                    "ecuaciones diferenciales.",
                    lateral,
                )
                self.assertNotIn("identidad-vanessaedo", principal)
                self.assertNotIn("pie-vanessaedo", principal)

    def test_menu_lateral_completo_y_seleccion(self):
        app = self.crear_app()
        claves = [
            "menu_inicio", "menu_introduccion", "menu_separables",
            "menu_lineales_primer_orden",
            "menu_factor_integrante", "menu_exactas", "menu_no_exactas",
            "menu_factor_integrante_no_exactas", "menu_lotka", "menu_sympy",
            "menu_numpy", "menu_ayuda", "menu_manual", "menu_acerca",
            "menu_imagen",
        ]
        botones = {b.key: b for b in app.sidebar.button}
        self.assertEqual(sorted(botones), sorted(claves))

        app.button(key="menu_exactas").click().run()
        seleccionados = [
            b.key for b in app.sidebar.button if b.proto.type == "primary"
        ]
        self.assertEqual(seleccionados, ["menu_exactas"])

    def test_separables_procedimiento_e_interpretacion(self):
        app = self.crear_app()
        app.button(key="menu_separables").click().run()
        app.text_input(key="ecuacion_separable").set_value("dy/dx = x/y").run()
        app.checkbox(key="separable_usar_condicion").check().run()
        app.number_input(key="separable_y0").set_value(-2.0).run()
        app.button(key="separable_resolver").click().run()

        self.assertEqual(len(app.exception), 0)
        resultado = app.session_state["separable_resultado"]
        self.assertEqual(
            resultado["solucion_particular"].rhs, -sp.sqrt(x**2 + 4)
        )
        textos = " ".join(m.value for m in app.markdown)
        self.assertIn("Paso 1. Ecuación ingresada", textos)
        self.assertIn("Paso 9. Verificación", textos)
        self.assertIn("punto inicial", textos)

    def test_menu_con_introduccion_ocr_y_documentacion(self):
        app = self.crear_app()
        claves = {b.key for b in app.button}

        self.assertIn("menu_introduccion", claves)
        self.assertIn("menu_imagen", claves)

        for clave, titulo in (
            ("menu_introduccion", "Introducción a las ecuaciones diferenciales"),
            ("menu_imagen", "Ecuación desde imagen (OCR)"),
            ("menu_ayuda", "Ayuda"),
            ("menu_manual", "Manual de usuario"),
            ("menu_acerca", "Acerca del proyecto"),
        ):
            with self.subTest(pagina=clave):
                app.button(key=clave).click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(app.title[0].value, titulo)

    def test_inicio_sin_botones_abrir(self):
        app = self.crear_app()
        self.assertEqual(len(app.exception), 0)
        self.assertFalse(
            any(b.label.startswith("Abrir") for b in app.button)
        )
        self.assertEqual(len(app.get("plotly_chart")), 1)

    def test_calculadora_sympy(self):
        app = self.crear_app()
        app.button(key="menu_sympy").click().run()
        app.text_input(key="sympy_calc_expresion").set_value("x^3").run()
        app.button(key="sympy_calc_boton").click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertEqual(
            app.session_state["sympy_calc_resultado"]["resultado"], 3 * x**2
        )

    def test_evaluador_numpy_rechaza_codigo(self):
        app = self.crear_app()
        app.button(key="menu_numpy").click().run()
        app.text_input(key="numpy_formula").set_value("__import__('os')").run()
        app.button(key="numpy_evaluar").click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertIsNone(app.session_state["numpy_resultado"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
