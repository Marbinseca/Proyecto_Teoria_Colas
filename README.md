# 📊 Analizador Avanzado de Teoría de Colas

## Demo de la aplicacion: [![Hugging Face Spaces](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Spaces-blue)](https://huggingface.co/spaces/marbinseca/teoria-colas-analizador)

Una aplicación web interactiva desarrollada en Python para el análisis y simulación de sistemas de colas, diseñada para estudiantes e investigadores en operaciones, ingeniería industrial y ciencias de la computación.

## 🚀 Características Principales

### 📈 Modelos de Colas Implementados
- **M/M/1** - Llegadas Poisson, servicio exponencial, un servidor.
- **M/M/c** - Múltiples servidores en paralelo.
- **M/M/1/K** - Capacidad finita del sistema.
- **M/G/1** - Servicio con distribución general (Fórmula de Pollaczek-Khinchine).
- **M/D/1** - Servicio determinístico.

### 🎯 Métricas Calculadas
- Utilización del sistema (ρ).
- Número promedio de clientes en el sistema (L) y en la cola (Lq).
- Tiempos promedio de espera en el sistema (W) y en la cola (Wq).
- Probabilidades de estado del sistema (P₀, Pₙ).
- Análisis de estabilidad del sistema.

### 📊 Visualizaciones Interactivas
- Dashboard completo con indicadores en tiempo real.
- Gráficos profesionales generados con Plotly.
- Interpretación de resultados y recomendaciones.

## 🛠️ Instalación y Ejecución

### Prerrequisitos
- Python 3.8 o superior.
- `pip` (gestor de paquetes de Python).

### Instalación
1.  **Clona o descarga este repositorio.**

2.  **Crea y activa un entorno virtual:**
    ```bash
    # Crea el entorno virtual
    python -m venv .venv

    # Activa el entorno virtual
    # En Windows:
    .venv\Scripts\activate
    # En macOS/Linux:
    source .venv/bin/activate
    ```

3.  **Instala las dependencias:**
    Puedes usar `pip` con el archivo `requirements.txt`:
    ```bash
    pip install -r requirements.txt
    ```
    O si prefieres `uv` (un gestor de paquetes más rápido):
    ```bash
    uv pip install -r requirements.txt
    ```

### Ejecución
Una vez instaladas las dependencias, ejecuta la aplicación con el siguiente comando:
```bash
python run_app.py
```
La aplicación estará disponible en tu navegador en la dirección `http://127.0.0.1:7860`.

## 📁 Estructura del Proyecto
```
.
├── src/
│   ├── queue_analyzer.py   # Lógica principal y creación de la interfaz con Gradio.
│   ├── main.py             # Punto de entrada alternativo.
│   └── __init__.py
├── .gitignore
├── pyproject.toml
├── README                # Este archivo.
├── requirements.txt      # Lista de dependencias de Python.
└── run_app.py            # Script principal para ejecutar la aplicación.
```

## 🤝 Contribuciones
Las contribuciones son bienvenidas. Si tienes ideas para nuevas características o mejoras, por favor abre un *issue* o envía un *pull request*.