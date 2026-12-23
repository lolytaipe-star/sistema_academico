import os
import libsql
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

DEFAULT_TURSO_URL = "libsql://sistema-academico-lolytaipe-star.aws-us-east-1.turso.io"
DEFAULT_TURSO_TOKEN = (
    "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9."
    "eyJhIjoicnciLCJpYXQiOjE3OTc5ODY5NjAsImlkIjoiMDFhMmEwNWYtM2YwMS03OTBhLWI3ZjAtNDgyYjZhMDExYWU3Iiwia2lkIjoiTzRZdDAyTE5YcDRqWkhZRW9xaWRxaVhCMENiYUZzckZpV09nWUx5NWtXRSIsInJpZCI6ImNhNTZhYzE2LWQ1ZjgtNDhjNS05Mzg1LTcwMDZhMzRjZTg2ZSJ9."
    "yRiPtQ_BbwACrtPyBGuT937x5CKhBYQTnF8rleIp9C4ZfV3zULeW6d5HwlcVIE8nKiySC0uGKEaMBaEZhWDKAQ"
)

_db_ready = False


def get_db():
    url = (os.environ.get("TURSO_DATABASE_URL") or DEFAULT_TURSO_URL).strip()
    auth_token = (os.environ.get("TURSO_AUTH_TOKEN") or DEFAULT_TURSO_TOKEN).strip()
    return libsql.connect(url, auth_token=auth_token)


def init_db():
    conn = get_db()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS estudiantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                nota_medio_ciclo REAL NOT NULL,
                nota_fin_ciclo REAL NOT NULL,
                asistencia REAL NOT NULL,
                promedio_ciclo REAL NOT NULL,
                nota_recuperacion REAL,
                promedio_recuperacion REAL,
                estado TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                creado_en TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def ensure_db():
    global _db_ready
    if _db_ready:
        return
    try:
        init_db()
        _db_ready = True
    except Exception as exc:
        app.logger.error("Error inicializando Turso: %s", exc)


def evaluar_estudiante(
    medio_ciclo: float,
    fin_ciclo: float,
    asistencia: float,
    recuperacion: float | None,
):
    promedio_ciclo = round((medio_ciclo + fin_ciclo) / 2.0, 2)
    promedio_recuperacion = None

    # Pasos 5-6: Evaluar asistencia (< 75 reprueba por faltas)
    if asistencia < 75:
        return (
            promedio_ciclo,
            None,
            "REPROBADO",
            "El estudiante reprueba por faltas",
        )

    # Pasos 7-9: Promedio de ciclo < 4 reprueba por notas
    if promedio_ciclo < 4:
        return (
            promedio_ciclo,
            None,
            "REPROBADO",
            "El estudiante reprueba por notas",
        )

    # Pasos 10-11: Promedio de ciclo >= 7 aprueba directamente
    if promedio_ciclo >= 7:
        return (
            promedio_ciclo,
            None,
            "APROBADO",
            "El estudiante aprueba con notas de medio ciclo y fin de ciclo",
        )

    # Pasos 12-17: Recuperación (promedio entre 4 y < 7)
    if recuperacion is None:
        return (
            promedio_ciclo,
            None,
            "PENDIENTE",
            "El estudiante debe dar la prueba de recuperación",
        )

    promedio_recuperacion = round((promedio_ciclo + recuperacion) / 2.0, 2)

    if promedio_recuperacion >= 7:
        return (
            promedio_ciclo,
            promedio_recuperacion,
            "APROBADO",
            "El estudiante aprueba con el examen de recuperación",
        )

    return (
        promedio_ciclo,
        promedio_recuperacion,
        "REPROBADO",
        "El estudiante reprueba por notas con el examen de recuperación",
    )


@app.route("/", methods=["GET", "POST"])
def index():
    ensure_db()
    error = None

    form_data = {
        "nombre_apellido": (
            request.form.get("nombre") or request.form.get("nombre_apellido") or ""
        ).strip(),
        "nota_medio_ciclo": (request.form.get("nota_medio_ciclo") or "").strip(),
        "nota_fin_ciclo": (request.form.get("nota_fin_ciclo") or "").strip(),
        "asistencia": (request.form.get("asistencia") or "").strip(),
        "nota_recuperacion": (request.form.get("nota_recuperacion") or "").strip(),
    }

    if request.method == "POST":
        nombre = form_data["nombre_apellido"]
        medio_raw = form_data["nota_medio_ciclo"]
        fin_raw = form_data["nota_fin_ciclo"]
        asistencia_raw = form_data["asistencia"]
        rec_raw = form_data["nota_recuperacion"]

        try:
            if not nombre:
                raise ValueError("Ingrese el nombre y apellido del estudiante.")

            nota_medio = float(medio_raw)
            nota_fin = float(fin_raw)
            asistencia = float(asistencia_raw)
            nota_rec = float(rec_raw) if rec_raw != "" else None

            promedio_ciclo, promedio_rec, estado, mensaje = evaluar_estudiante(
                nota_medio, nota_fin, asistencia, nota_rec
            )

            conn = get_db()
            try:
                conn.execute(
                    """
                    INSERT INTO estudiantes (
                        nombre,
                        nota_medio_ciclo,
                        nota_fin_ciclo,
                        asistencia,
                        promedio_ciclo,
                        nota_recuperacion,
                        promedio_recuperacion,
                        estado,
                        mensaje
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        nombre,
                        nota_medio,
                        nota_fin,
                        asistencia,
                        promedio_ciclo,
                        nota_rec,
                        promedio_rec,
                        estado,
                        mensaje,
                    ),
                )
                conn.commit()
            finally:
                conn.close()

            return redirect(url_for("index"))

        except ValueError as exc:
            error = str(exc) if str(exc) else "Revise los valores numéricos ingresados."
        except Exception as exc:
            error = f"Error al guardar en Turso: {exc}"

    estudiantes = []
    try:
        conn = get_db()
        try:
            cursor = conn.execute(
                """
                SELECT
                    id,
                    nombre,
                    nota_medio_ciclo,
                    nota_fin_ciclo,
                    asistencia,
                    promedio_ciclo,
                    nota_recuperacion,
                    promedio_recuperacion,
                    estado,
                    mensaje,
                    creado_en
                FROM estudiantes
                ORDER BY id DESC
                """
            )
            rows = cursor.fetchall()
        finally:
            conn.close()

        estudiantes = [
            {
                "id": r[0],
                "nombre": r[1],
                "nota_medio_ciclo": r[2],
                "nota_fin_ciclo": r[3],
                "asistencia": r[4],
                "promedio_ciclo": r[5],
                "nota_recuperacion": r[6],
                "promedio_recuperacion": r[7],
                "estado": r[8],
                "mensaje": r[9],
                "creado_en": r[10],
            }
            for r in rows
        ]
    except Exception as exc:
        if not error:
            error = f"Error al consultar Turso: {exc}"

    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["estado"] == "APROBADO")
    reprobados = sum(1 for e in estudiantes if e["estado"] == "REPROBADO")
    pendientes = sum(1 for e in estudiantes if e["estado"] == "PENDIENTE")

    resumen = {
        "total": total,
        "aprobados": aprobados,
        "reprobados": reprobados,
        "pendientes": pendientes,
    }

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        resumen=resumen,
        error=error,
        form_data=form_data,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)