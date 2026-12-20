# Klaia

Analiza textos y muestra un resumen, las entidades clave, el tono y las acciones sugeridas.

## Instalar

Requiere Python 3.10 o posterior.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Iniciar

```bash
.venv/bin/python app.py
```

Abre http://localhost:5001. Para detener el servidor, pulsa `Ctrl+C`.

## Activar la IA

Sin clave, Klaia funciona en **modo demo**: usa reglas simples y sus resultados son aproximados.

1. Copia `.env.example` a `.env`.
2. Escribe en `.env` tu `ANTHROPIC_API_KEY`, creada en [Claude Console](https://platform.claude.com).
3. Reinicia el servidor.

Con la clave configurada, cada texto que analices se envía a la API de Anthropic y consume saldo.

| Variable | Por defecto | Uso |
|---|---|---|
| `ANTHROPIC_API_KEY` | vacía | Clave de la API |
| `ANTHROPIC_MODEL` | `claude-sonnet-5-5` | Modelo de análisis |
| `PORT` | `5001` | Puerto local |

## API

`POST /api/analizar`

```json
{ "texto": "...", "tipo": "completo" }
```

`tipo` admite `completo`, `resumen`, `entidades`, `tono` y `acciones`.

El servidor incluido es para uso local, no para producción.
