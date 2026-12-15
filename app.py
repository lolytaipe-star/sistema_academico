import os
from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave-dev-sistema-academico")


def evaluar_estudiante(
    nombre_apellido,
    nota_medio_ciclo,
    nota_fin_ciclo,
    puntaje_asistencia,
    nota_recuperacion=None,
):
    resultado = {
        "nombre_apellido": nombre_apellido,
        "nota_medio_ciclo": nota_medio_ciclo,
        "nota_fin_ciclo": nota_fin_ciclo,
        "puntaje_asistencia": puntaje_asistencia,
        "nota_recuperacion": nota_recuperacion,
        "promedio_ciclo": None,
        "promedio_recuperacion": None,
        "requiere_recuperacion": False,
        "mensaje": "",
        "estado": "neutral",
    }

    if puntaje_asistencia < 75:
        resultado["mensaje"] = "El estudiante reprueba por faltas"
        resultado["estado"] = "reprobado"
        return resultado

    promedio_ciclo = (nota_medio_ciclo + nota_fin_ciclo) / 2
    resultado["promedio_ciclo"] = round(promedio_ciclo, 2)

    if promedio_ciclo < 4:
        resultado["mensaje"] = "El estudiante reprueba por notas"
        resultado["estado"] = "reprobado"
    elif promedio_ciclo >= 7:
        resultado["mensaje"] = "El estudiante aprueba con notas de medio ciclo y fin de ciclo"
        resultado["estado"] = "aprobado"
    else:
        resultado["requiere_recuperacion"] = True
        if nota_recuperacion is None:
            resultado["mensaje"] = "El estudiante debe dar la prueba de recuperación"
            resultado["estado"] = "recuperacion"
        else:
            promedio_recuperacion = (promedio_ciclo + nota_recuperacion) / 2
            resultado["promedio_recuperacion"] = round(promedio_recuperacion, 2)
            if promedio_recuperacion >= 7:
                resultado["mensaje"] = "El estudiante aprueba con el examen de recuperación"
                resultado["estado"] = "aprobado"
            else:
                resultado["mensaje"] = "El estudiante reprueba por notas con el examen de recuperación"
                resultado["estado"] = "reprobado"

    return resultado


def obtener_estudiantes():
    return session.get("estudiantes", [])


def guardar_estudiantes(estudiantes):
    session["estudiantes"] = estudiantes
    session.modified = True


@app.route("/", methods=["GET", "POST"])
def index():
    estudiantes = obtener_estudiantes()
    pendiente_recuperacion = None
    error = None

    form_data = {
        "nombre_apellido": "",
        "nota_medio_ciclo": "",
        "nota_fin_ciclo": "",
        "puntaje_asistencia": "",
        "nota_recuperacion": "",
    }

    if request.method == "POST":
        accion = request.form.get("accion", "agregar")

        if accion == "limpiar":
            guardar_estudiantes([])
            return redirect(url_for("index"))

        form_data["nombre_apellido"] = request.form.get("nombre_apellido", "").strip()
        form_data["nota_medio_ciclo"] = request.form.get("nota_medio_ciclo", "").strip()
        form_data["nota_fin_ciclo"] = request.form.get("nota_fin_ciclo", "").strip()
        form_data["puntaje_asistencia"] = request.form.get("puntaje_asistencia", "").strip()
        form_data["nota_recuperacion"] = request.form.get("nota_recuperacion", "").strip()

        try:
            if not form_data["nombre_apellido"]:
                raise ValueError("Debe ingresar el nombre y apellido del estudiante.")

            nota_medio_ciclo = float(form_data["nota_medio_ciclo"])
            nota_fin_ciclo = float(form_data["nota_fin_ciclo"])
            puntaje_asistencia = float(form_data["puntaje_asistencia"])
            nota_recuperacion = (
                float(form_data["nota_recuperacion"])
                if form_data["nota_recuperacion"] != ""
                else None
            )

            evaluacion = evaluar_estudiante(
                nombre_apellido=form_data["nombre_apellido"],
                nota_medio_ciclo=nota_medio_ciclo,
                nota_fin_ciclo=nota_fin_ciclo,
                puntaje_asistencia=puntaje_asistencia,
                nota_recuperacion=nota_recuperacion,
            )

            if evaluacion["requiere_recuperacion"] and nota_recuperacion is None:
                pendiente_recuperacion = evaluacion
            else:
                estudiantes.append(evaluacion)
                guardar_estudiantes(estudiantes)

                if accion == "agregar_otro":
                    form_data = {
                        "nombre_apellido": "",
                        "nota_medio_ciclo": "",
                        "nota_fin_ciclo": "",
                        "puntaje_asistencia": "",
                        "nota_recuperacion": "",
                    }

        except ValueError as exc:
            error = str(exc) if str(exc) else "Por favor, ingrese valores numéricos válidos."

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        pendiente_recuperacion=pendiente_recuperacion,
        error=error,
        form_data=form_data,
    )


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=puerto)