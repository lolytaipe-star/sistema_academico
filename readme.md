# Sistema de Evaluación Académica Web

**Autora:** Maria Taipe

## Descripción del Proyecto

Aplicación web desarrollada en **Python** con **Flask** que permite registrar y evaluar el rendimiento académico de múltiples estudiantes de forma rápida y organizada. El sistema automatiza el cálculo de promedios y determina el estado final de cada estudiante según su puntaje de asistencia y sus calificaciones de medio ciclo, fin de ciclo y examen de recuperación.

### Características principales
- **Formulario interactivo:** Permite ingresar el nombre y apellido del estudiante, nota de medio ciclo, nota de fin de ciclo y puntaje de asistencia.
- **Evaluación automática:**
  - Si la asistencia es menor a `75`, el estudiante reprueba por faltas.
  - Si el promedio del ciclo es menor a `4`, reprueba por notas.
  - Si el promedio del ciclo es mayor o igual a `7`, aprueba directamente.
  - Si el promedio del ciclo está entre `4` y menor que `7`, habilita el campo para ingresar la **nota de recuperación** y recalcula el promedio final.
- **Registro múltiple:** Incluye botones para guardar y continuar agregando más estudiantes, además de una opción para limpiar la tabla.
- **Tabla de resultados:** Muestra el historial de todos los estudiantes evaluados en la sesión junto con sus promedios y estado final.
- **Listo para Render:** Configurado para leer la variable de entorno `PORT` y ejecutarse mediante `gunicorn`.

---

## Estructura del Proyecto

```text
proyecto_notas/
├── app.py
├── requirements.txt
├── README.md
└── templates/
    └── index.html
```

---

## Requisitos Previos

- **Python 3.8** o superior
- **pip** (gestor de paquetes de Python)

---

## Cómo Ejecutar el Proyecto en Local

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/tu-usuario/tu-repositorio.git
   cd tu-repositorio
   ```

2. **Crear y activar un entorno virtual (opcional pero recomendado):**
   - En **Windows:**
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
   - En **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la aplicación:**
   - **Modo desarrollo (Flask):**
     ```bash
     python app.py
     ```
   - **Modo producción (Gunicorn):**
     - En **Linux / macOS:**
       ```bash
       PORT=5000 gunicorn app:app
       ```
     - En **Windows (PowerShell):**
       ```powershell
       $env:PORT="5000"; gunicorn app:app
       ```

5. **Abrir en el navegador:**
   Ingresa a `http://127.0.0.1:5000` o `http://localhost:5000`.

---

## Despliegue en Render

Para publicar este proyecto en **Render** como un *Web Service*, utiliza la siguiente configuración:

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`