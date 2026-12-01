import sympy as sp

from src.core.parser import x
from src.metodos.variables_separables import resolver_separable
from src.numerico.evaluador_numpy import evaluar_solucion
from src.modelos.lotka_volterra import (
    simular_lotka_volterra,
    puntos_equilibrio,
)


def probar_variables_separables():

    print()
    print("=" * 70)
    print("1. PRUEBA VARIABLES SEPARABLES")
    print("=" * 70)

    resultado = resolver_separable(
        "dy/dx = 3*y",
        True,
        0,
        2,
    )

    print(
        "Solución particular:",
        resultado["solucion_particular"],
    )

    print(
        "Verificación:",
        resultado["verificada"],
    )

    assert resultado["verificada"] is True

    print("VARIABLES SEPARABLES: OK")


def probar_numpy():

    print()
    print("=" * 70)
    print("2. PRUEBA NUMPY")
    print("=" * 70)

    solucion = sp.Eq(
        sp.Function("y")(x),
        2 * sp.exp(3 * x),
    )

    valores_x, valores_y = evaluar_solucion(
        solucion,
        inicio=0,
        fin=2,
        cantidad=5,
    )

    print("Valores x:")
    print(valores_x)

    print("Valores y:")
    print(valores_y)

    assert len(valores_x) == 5
    assert len(valores_y) == 5

    print("NUMPY: OK")


def probar_lotka_volterra():

    print()
    print("=" * 70)
    print("3. PRUEBA MODELO LOTKA-VOLTERRA")
    print("=" * 70)

    simulacion = simular_lotka_volterra(
        alpha=0.10,
        beta=0.02,
        delta=0.01,
        gamma=0.10,
        presas0=40,
        depredadores0=9,
        tiempo_final=80,
        pasos=1000,
    )

    print(
        "Cantidad de valores:",
        len(simulacion["tiempo"]),
    )

    print(
        "Presas iniciales:",
        simulacion["presas"][0],
    )

    print(
        "Depredadores iniciales:",
        simulacion["depredadores"][0],
    )

    equilibrios = puntos_equilibrio(
        alpha=0.10,
        beta=0.02,
        delta=0.01,
        gamma=0.10,
    )

    print(
        "Equilibrio de coexistencia:",
        equilibrios["coexistencia"],
    )

    assert len(simulacion["tiempo"]) == 1000

    print("LOTKA-VOLTERRA: OK")


if __name__ == "__main__":

    probar_variables_separables()
    probar_numpy()
    probar_lotka_volterra()

    print()
    print("=" * 70)
    print("TODAS LAS PRUEBAS FINALIZARON CORRECTAMENTE")
    print("=" * 70)