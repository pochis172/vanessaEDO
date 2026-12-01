
import traceback
from pathlib import Path

from src.metodos.variables_separables import resolver_separable


resultados = []


def registrar(mensaje=""):
    print(mensaje)
    resultados.append(str(mensaje))


def probar_ecuacion(
    nombre,
    ecuacion,
    condicion=False,
    x0=0,
    y0=1
):
    registrar("\n" + "=" * 75)
    registrar(f"PRUEBA: {nombre}")
    registrar("=" * 75)

    try:
        resultado = resolver_separable(
            ecuacion,
            usar_condicion=condicion,
            x0=x0,
            y0=y0
        )

        registrar("ESTADO: PROCESADA")
        registrar(f"Ecuación original: {resultado['texto_original']}")
        registrar(f"Forma estándar: {resultado['forma_estandar']}")
        registrar(f"Expresión: {resultado['expresion']}")

        registrar("\n--- SEPARACIÓN ---")
        registrar(f"Coeficiente: {resultado['coeficiente']}")
        registrar(f"Parte de x: {resultado['parte_x']}")
        registrar(f"Parte de y: {resultado['parte_y']}")
        registrar(f"Lado de y: {resultado['lado_y']}")
        registrar(f"Lado de x: {resultado['lado_x']}")

        registrar("\n--- INTEGRACIÓN ---")
        registrar(f"Integral de y: {resultado['integral_y']}")
        registrar(f"Integral de x: {resultado['integral_x']}")
        registrar(
            f"Ecuación integrada: "
            f"{resultado['ecuacion_integrada']}"
        )

        registrar("\n--- SOLUCIONES CONSTANTES ---")
        registrar(
            str(resultado["soluciones_constantes_verificadas"])
        )

        registrar("\n--- SOLUCIÓN GENERAL ---")
        registrar(str(resultado["solucion_general"]))

        if condicion:
            registrar("\n--- CONDICIÓN INICIAL ---")
            registrar(str(resultado["condicion"]))

            registrar("\n--- SOLUCIÓN PARTICULAR ---")
            registrar(str(resultado["solucion_particular"]))

        registrar("\n--- VERIFICACIÓN ---")
        registrar(f"Resultado verificado: {resultado['verificada']}")

        return resultado

    except Exception as error:
        registrar("\nESTADO: ERROR CONTROLADO")
        registrar(f"Tipo de error: {type(error).__name__}")
        registrar(f"Mensaje: {error}")
        registrar("\nDetalle técnico:")
        registrar(traceback.format_exc())

        return None


def ejecutar_pruebas():
    registrar("INICIO DE PRUEBAS DEL MÓDULO")
    registrar("VARIABLES SEPARABLES - VANESSAEDO")

    # PRUEBA 1
    probar_ecuacion(
        nombre="Ecuación sencilla",
        ecuacion="dy/dx = x*y"
    )

    # PRUEBA 2
    probar_ecuacion(
        nombre="Ecuación con condición inicial",
        ecuacion="dy/dx = 3*y",
        condicion=True,
        x0=0,
        y0=2
    )

    # PRUEBA 3
    probar_ecuacion(
        nombre="Ecuación escrita con diferenciales",
        ecuacion="x dx + y dy = 0"
    )

    # PRUEBA 4
    probar_ecuacion(
        nombre="Ecuación no separable",
        ecuacion="dy/dx = x + y"
    )

    registrar("\n" + "=" * 75)
    registrar("FIN DE LAS PRUEBAS")
    registrar("=" * 75)

    # Guardar todos los resultados en un archivo.
    ruta = Path("resultado_pruebas_variables.txt")

    ruta.write_text(
        "\n".join(resultados),
        encoding="utf-8"
    )

    registrar(
        f"\nResultados guardados en: {ruta.resolve()}"
    )


if __name__ == "__main__":
    ejecutar_pruebas()
