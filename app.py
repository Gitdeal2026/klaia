"""Servidor web de Klaia."""

import logging
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from analyzer import TIPOS, ErrorDeAnalisis, analizar_con_ia
from mock_analyzer import analizar_demo

load_dotenv()

MAX_CARACTERES = 50_000

app = Flask(__name__)
app.json.ensure_ascii = False
app.json.sort_keys = False
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
logging.basicConfig(level=logging.INFO)


def hay_clave() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY", "").strip())


def error(mensaje: str, estado: int):
    return jsonify({"error": mensaje}), estado


@app.get("/")
def inicio():
    return render_template(
        "index.html", max_caracteres=MAX_CARACTERES, modo_demo=not hay_clave()
    )


@app.post("/api/analizar")
def analizar():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return error("La petición debe ser un JSON válido.", 400)

    texto = datos.get("texto")
    tipo = datos.get("tipo", "completo")

    if not isinstance(texto, str) or not texto.strip():
        return error("Escribe o pega un texto para analizar.", 400)
    if len(texto) > MAX_CARACTERES:
        return error("El texto supera el límite de 50.000 caracteres.", 400)
    if not isinstance(tipo, str) or tipo not in TIPOS:
        return error("El tipo de análisis no es válido.", 400)

    secciones = TIPOS[tipo]
    if not hay_clave():
        return jsonify({"modo": "demo", **analizar_demo(texto, secciones)})

    try:
        return jsonify({"modo": "ia", **analizar_con_ia(texto, secciones)})
    except ErrorDeAnalisis as exc:
        return error(str(exc), 500)
    except Exception as exc:
        # Solo el tipo: el mensaje podría contener parte del texto del usuario.
        app.logger.error("Fallo inesperado en el análisis: %s", type(exc).__name__)
        return error("No se pudo completar el análisis. Inténtalo de nuevo.", 500)


@app.errorhandler(413)
def demasiado_grande(_):
    return error("El texto supera el límite de 50.000 caracteres.", 400)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5001")))
