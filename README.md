# VanessaEDO

**Herramienta educativa para el estudio de las ecuaciones diferenciales.**
Desarrollado con Python · SymPy · NumPy · Streamlit.

VanessaEDO es una aplicación web local, escrita en Python, para aprender y resolver ecuaciones diferenciales ordinarias de primer orden. Muestra cada procedimiento paso a paso, verifica los resultados y aplica las ecuaciones diferenciales al modelo depredador-presa de Lotka-Volterra.

Todos los resultados se calculan con **SymPy** (cálculo simbólico) y **NumPy** (cálculo numérico), las herramientas obligatorias del curso. Ningún resultado está escrito a mano.

---

## Objetivos

**Objetivo general.** Desarrollar un programa que resuelva ecuaciones diferenciales de primer orden por los métodos del curso, explique el procedimiento y valide los resultados numéricamente, usando Python, SymPy y NumPy.

**Objetivos específicos.**

1. Implementar los métodos de resolución de ecuaciones diferenciales del curso.
2. Aplicar SymPy para los cálculos simbólicos.
3. Utilizar NumPy para el análisis numérico.
4. Generar tablas y gráficas de las soluciones.
5. Simular un modelo matemático (Lotka-Volterra).
6. Facilitar el aprendizaje mediante procedimientos explicados paso a paso.

---

## Tecnologías

| Tecnología | Uso en el proyecto |
|---|---|
| Python 3.12 o superior | Lenguaje de todo el programa (probado con 3.14.5). |
| SymPy | Derivadas, integrales, `dsolve`, verificación con `checkodesol` y equilibrios. |
| NumPy | Evaluación de soluciones, tablas, Euler y Runge-Kutta de cuarto orden. |
| Streamlit | Interfaz web que se abre en el navegador. |
| Matplotlib y Plotly | Gráficas de soluciones, campos de pendientes y del modelo. |
| Pandas | Tablas de resultados y descarga en CSV. |
| Pillow | Imágenes del programa. |
| OpenCV y Tesseract OCR | Lectura de ecuaciones desde fotografías (módulo «Ecuación desde imagen»). |

SciPy no se utiliza: la simulación usa un RK4 implementado con NumPy.

---

## Módulos

**Menú principal**

- **Inicio:** presentación, tarjetas de los módulos y un primer ejemplo (dy/dx = ky) con su gráfica.
- **Introducción:** qué es una ecuación diferencial, conceptos básicos y el ejemplo ilustrado dy/dx = 2x con familia de soluciones, tabla y gráfica.

**Métodos de resolución**

1. Ecuaciones de variables separables.
2. Ecuaciones lineales de primer orden.
3. Factor integrante.
4. Ecuaciones exactas.
5. Ecuaciones no exactas.
6. Factor integrante para ecuaciones no exactas.

Cada método tiene estas partes:

- Explicación: qué es, cómo funciona y aplicaciones reales.
- Formulario.
- Ejemplo resuelto.
- Práctica.
- **Pizarra matemática:**
  - campo para escribir o pegar la ecuación;
  - lista de ejemplos;
  - teclado matemático;
  - vista previa;
  - condición inicial.
- Resultados: procedimiento, verificación, tabla y gráfica.

Cada pizarra indica con ✅ o ❌ si la ecuación escrita corresponde a ese método y, si no, qué módulo usar. Se aceptan multiplicación implícita (2xy), coma decimal, π, |x| y letras como constantes (k, a, m...). Cada método tiene su propio motor matemático, independiente de los demás.

**Modelo matemático**

- **Lotka-Volterra** (secciones A–G):
  - A. Qué es el modelo.
  - B. Formulación y equilibrios.
  - C. Pizarra del modelo: el estudiante escribe dx/dt y dy/dt y obtiene el análisis paso a paso (parámetros, equilibrios, jacobiana, cantidad conservada, RK4); también puede escribir solo los parámetros.
  - D. Resultados: 4 gráficas, cada una explicada con los datos de la simulación.
  - E. Tabla descargable.
  - F. Análisis y comparación de escenarios.

**Herramientas**

- **SymPy:**
  - Qué es, para qué sirve y cómo funciona.
  - Operaciones y formulario de funciones.
  - Ejemplos resueltos.
  - Calculadora simbólica con resultados paso a paso y la regla aplicada (potencia, producto, cadena, partes, sustitución...).
  - Laboratorio de EDO.
- **NumPy:**
  - Qué es, arreglos, operaciones y funciones.
  - Evaluación numérica, tablas y gráficas.
  - Aplicaciones en EDO: Euler y RK4 comparados con la solución exacta.
  - Calculadora numérica: funciones, estadística, vectores y matrices (suma, producto, transpuesta, determinante, inversa y sistemas A·x = b).

**Documentación**

- **Ayuda**, **Manual de usuario** y **Acerca del proyecto**.

**Lectura de imágenes**

- **Ecuación desde imagen (OCR):** reconoce la ecuación de una fotografía con Tesseract, indica a qué método corresponde y la abre en ese módulo. Requiere tener instalado Tesseract OCR.

---

## Instalación

Requisitos: **Python 3.12 o superior**, agregado al PATH, y **Tesseract OCR** (solo para el módulo de lectura de imágenes).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

En Windows también puede usarse el script incluido, que crea el entorno e instala todo:

```powershell
instalar.bat
```

## Ejecución

```powershell
streamlit run app.py
```

O bien, con doble clic en `iniciar.bat`.

La aplicación se abre en el navegador en `http://localhost:8501`. Para cerrarla, pulsa **Ctrl + C** en la ventana de la terminal.

Para la instalación desde una memoria USB, con o sin Internet, consulta [README_INSTALACION.md](README_INSTALACION.md).

---

## Pruebas

Con el entorno virtual activado y desde la carpeta principal:

```powershell
python -m pruebas.prueba_semana1
python -m pruebas.prueba_semana8_11
python -m pruebas.prueba_semana11_final
python -m pruebas.prueba_modulos_finales
python -m pruebas.prueba_app_streamlit
```

Cada batería termina con `OK` si todas las pruebas pasan.

---

## Estructura del proyecto

```text
VanessaEDO/
├── app.py                      # punto de entrada: navegación e Inicio
├── requirements.txt            # dependencias con versiones probadas
├── instalar.bat                # instalación en Windows
├── iniciar.bat                 # inicio de la aplicación en Windows
├── README.md
├── README_INSTALACION.md
├── .streamlit/config.toml      # tema de la interfaz
│
├── src/
│   ├── core/                   # lectura de ecuaciones, verificación del tipo, condiciones iniciales
│   ├── metodos/                # motores matemáticos e interfaz de los 6 métodos
│   ├── modelos/                # modelo Lotka-Volterra (RK4, equilibrios, análisis)
│   ├── numerico/               # evaluador numérico con NumPy
│   ├── ocr/                    # lectura de ecuaciones desde imágenes (Tesseract)
│   └── ui/                     # menú, páginas, pizarra, gráficas, estilos y documentación
│
└── pruebas/                    # pruebas automáticas (unittest y AppTest de Streamlit)
```

---

## Texto guía

Dennis G. Zill, *Ecuaciones diferenciales con aplicaciones de modelado*.

## Autora

**Vanessa Ruiz**
