# CLAUDE.md — Klaia

Este archivo da contexto a Claude Code para trabajar en este repositorio.

## Qué es Klaia

Klaia es una aplicación web que analiza textos con IA. El usuario pega un texto largo (un documento, correo, contrato, artículo…), pulsa **Analizar** y recibe:

1. **Resumen**: 3 viñetas cortas con las ideas principales.
2. **Entidades clave**, agrupadas en:
   - Personas
   - Empresas / organizaciones
   - Fechas
   - Conceptos clave
3. **Tono del documento**: una etiqueta principal (p. ej. formal, informal, urgente, neutral, persuasivo, técnico) y una frase breve que lo justifique.
4. **Acciones sugeridas**: tareas que se desprenden del texto.

Los resultados se muestran en **tarjetas** ordenadas y visualmente atractivas.

Prioridad: tener un MVP funcional rápido. Sin funciones extra (cuentas, base de datos, historial) a menos que se pidan.

## Stack

- **Python 3.10+** con **Flask**
- Un solo `index.html` con **Tailwind CSS por CDN** y JavaScript sin framework
- **SDK de Anthropic** (`anthropic`), llamado solo desde el servidor
- Modelo por defecto: `claude-sonnet-5-5` (configurable con `ANTHROPIC_MODEL`)
- Sin `ANTHROPIC_API_KEY`, la app funciona en modo demo

## Estructura esperada

```
app.py                # Rutas, validación y errores
analyzer.py           # Esquema, prompt y llamada a Claude
mock_analyzer.py      # Modo demo con reglas simples, sin IA
templates/index.html  # Interfaz completa
```

## Contrato de la API

`POST /api/analizar`

Petición (`tipo`: `completo`, `resumen`, `entidades`, `tono` o `acciones`):
```json
{ "texto": "...", "tipo": "completo" }
```

Respuesta:
```json
{
  "modo": "ia",
  "resumen": ["...", "...", "..."],
  "entidades": { "personas": [], "organizaciones": [], "fechas": [], "conceptos": [] },
  "tono": { "etiqueta": "formal", "explicacion": "..." },
  "acciones": ["..."]
}
```

Reglas:
- Las secciones no pedidas valen `null`. `modo` es `ia` o `demo`.
- Usar salida estructurada validada con Pydantic.
- Responder en el mismo idioma del texto; la etiqueta de tono sale de una lista fija en español.
- Responder `400` a JSON inválido, texto vacío, más de 50.000 caracteres o tipo desconocido.
- Ante fallos de la API, devolver `500` con un mensaje legible, sin detalles internos ni el texto del usuario en el log.
- Si hay clave y la llamada falla, mostrar el error; nunca pasar a demo en silencio.

## Diseño y UI

- Estilo **moderno y limpio**: mucho espacio en blanco, tipografía sans-serif clara, esquinas redondeadas, sombras suaves.
- Encabezado con el nombre **Klaia** y una línea corta que explique qué hace.
- **Textarea grande** (alto mínimo ~300 px) con placeholder y contador de caracteres.
- Botón **Analizar** destacado; deshabilitado si el texto está vacío o hay un análisis en curso.
- Estado de carga visible (spinner o esqueletos en las tarjetas).
- Texto a la izquierda y tarjetas a la derecha: Resumen, Entidades, Tono, Acciones. Responsive (una columna en móvil).
- Entidades mostradas como chips/etiquetas por categoría; si una categoría está vacía, indicarlo ("No se encontraron fechas").
- Tono con un badge de color según la etiqueta (p. ej. urgente = rojo/naranja, formal = azul, neutral = gris).
- Selector de modo claro/oscuro en la barra superior: sigue al sistema hasta que el usuario elige, y recuerda la elección.
- Botones para copiar el informe y descargarlo como Markdown (`crearInforme` en `index.html`).
- Accesible: labels en los campos, contraste suficiente, foco visible.

## Configuración

Variables en `.env` (nunca subirlo al repositorio; ver `.env.example`): `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` y `PORT`.

La API key se usa **solo en el servidor**; nunca exponerla al cliente.

## Comandos

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python app.py     # http://localhost:5001
```

El puerto 5000 suele estar ocupado por AirPlay en macOS.

## Convenciones

- Python con anotaciones de tipo; funciones pequeñas.
- Textos de la interfaz en español.
- Mantener el prompt en `analyzer.py` para ajustarlo en un solo sitio.
- En la interfaz, insertar los resultados como texto, nunca con `innerHTML`.
- Antes de dar una tarea por terminada, probar el flujo completo en el navegador con un texto de ejemplo.
