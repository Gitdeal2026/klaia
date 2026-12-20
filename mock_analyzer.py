"""Modo demo: analiza el texto con reglas simples, sin IA.

Los resultados son aproximados. La interfaz avisa de ello.
"""

import re
from collections import Counter

MAYUS = "A-ZÁÉÍÓÚÑÜ"
MINUS = "a-záéíóúñü"
PALABRA = rf"[{MAYUS}][{MINUS}]+"

MESES = (
    "enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|setiembre|octubre|"
    "noviembre|diciembre|january|february|march|april|may|june|july|august|september|"
    "october|november|december"
)
CALENDARIO = set(MESES.split("|")) | set(
    "lunes martes miércoles jueves viernes sábado domingo monday tuesday wednesday "
    "thursday friday saturday sunday".split()
)
FECHA = re.compile(
    rf"\b(?:\d{{1,2}}\s+de\s+(?:{MESES})(?:\s+(?:de|del)\s+\d{{4}})?"
    rf"|(?:{MESES})\s+\d{{1,2}}(?:,?\s+\d{{4}})?"
    rf"|\d{{1,2}}\s+(?:{MESES})(?:\s+\d{{4}})?"
    rf"|(?:{MESES})\s+(?:de\s+)?\d{{4}}"
    r"|\d{4}-\d{2}-\d{2}"
    r"|\d{1,2}/\d{1,2}/\d{2,4}"
    r"|(?:lunes|martes|miércoles|jueves|viernes|sábado|domingo"
    r"|monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b",
    re.IGNORECASE,
)

NOMBRE = re.compile(rf"\b{PALABRA}(?:[ \t]+(?:(?:de|del|la|y|of)[ \t]+)*{PALABRA}){{0,4}}")
ORG_SUFIJO = re.compile(
    rf"\b{PALABRA}(?:[ \t]+{PALABRA}){{0,3}},?[ \t]+"
    r"(?:S\.[ \t]?A\.(?:[ \t]?S\.)?|S\.[ \t]?L\.|S\.[ \t]?R\.[ \t]?L\.|SA|SL|SRL|SAS|Inc\.?|Ltd\.?|LLC|Corp\.?|GmbH)(?!\w)"
)
ORG_PREFIJOS = {
    "banco", "universidad", "ministerio", "grupo", "fundación", "instituto", "asociación",
    "ayuntamiento", "hospital", "compañía", "consultora", "estudio", "university", "bank",
    "ministry", "foundation", "institute", "dirección", "departamento", "equipo",
}

VACIAS = set(
    """
    el la los las un una unos unas de del al a en y o u que se su sus por para con sin como más
    pero este esta estos estas ese esa esos esas aquel es son fue ser será están está han ha hay
    lo le les nos mi tu ya no sí si también entre sobre hasta desde cuando donde durante antes
    después según cada todo toda todos todas otro otra muy nuestro nuestra nuestros nuestras
    hola buenos buenas estimado estimada estimados gracias saludos favor atentamente señor señora
    cordial cordialmente debe deben debemos tiene tienen puede pueden hacer tanto
    además asimismo finalmente sin embargo
    the an and or of to in on at for with from by is are was were be been this that these those
    it its as we you they he she our your their will would should must can could have has had not
    but about into after before please dear hello regards thanks also than then there when which
    """.split()
)

TONOS = {
    "urgente": "urgente urgencia inmediatamente inmediato inmediata crítico plazo "
    "urgent immediately asap deadline",
    "técnico": "servidor sistema datos algoritmo software código configuración api "
    "implementación protocolo versión server system database algorithm deployment",
    "formal": "estimado estimada estimados cláusula contrato atentamente presente conforme "
    "mediante asimismo cordialmente dispuesto dear sincerely hereby agreement pursuant",
    "informal": "hola oye jaja genial guay che bueno besos abrazo hey lol cool gonna",
    "persuasivo": "oferta descubre aprovecha exclusivo única mejor gratis garantizado offer "
    "discover exclusive best free guaranteed",
}
ACCION = re.compile(
    r"\b(?:deb(?:e|en|emos|erá|erán)|hay que|es necesario|neces(?:ita|itan|itamos)|"
    r"tiene[ns]? que|tenemos que|por favor|se solicita|se requiere|"
    r"must|should|please|needs? to|have to|required to)\b",
    re.IGNORECASE,
)


def _unicos(valores, limite: int) -> list[str]:
    vistos: dict[str, str] = {}
    for valor in valores:
        limpio = " ".join(valor.split())
        vistos.setdefault(limpio.casefold(), limpio)
    return list(vistos.values())[:limite]


def _frases(texto: str) -> list[str]:
    # No corta tras abreviaturas habituales (Sr., Dra., S.A.).
    partes = re.split(
        r"(?<!\bSr\.)(?<!\bDr\.)(?<!\bMr\.)(?<!\bSra\.)(?<!\bDra\.)(?<!\bMrs\.)"
        rf"(?<![{MAYUS}]\.)(?<=[.!?])\s+(?![{MINUS}])|\n+",
        texto,
    )
    return [p.strip(" \t-*•#") for p in partes if len(p.strip(" \t-*•#")) > 1]


def _palabras(texto: str) -> list[str]:
    return re.findall(r"[^\W\d_]+", texto.lower())


def _recortar(frase: str, limite: int = 200) -> str:
    if len(frase) <= limite:
        return frase
    return frase[:limite].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def _claves(texto: str) -> Counter:
    return Counter(p for p in _palabras(texto) if len(p) > 4 and p not in VACIAS)


def _resumen(texto: str) -> list[str]:
    claves = _claves(texto)
    frases = _unicos(_frases(texto), 2000)
    # Evita saludos y títulos cuando hay frases con más contenido.
    candidatas = [f for f in frases if len(_palabras(f)) >= 5]
    if len(candidatas) < 3:
        candidatas = frases

    def puntos(frase: str) -> float:
        palabras = _palabras(frase)
        return sum(claves[p] for p in set(palabras)) / (len(palabras) + 5) ** 0.5

    mejores = sorted(range(len(candidatas)), key=lambda i: -puntos(candidatas[i]))[:3]
    return [_recortar(candidatas[i]) for i in sorted(mejores)]


def _entidades(texto: str) -> dict:
    organizaciones = [m.group() for m in ORG_SUFIJO.finditer(texto)]
    resto = ORG_SUFIJO.sub(" | ", texto)
    personas = []
    for m in NOMBRE.finditer(resto):
        partes = m.group().split()
        # Quita palabras comunes en mayúscula por iniciar la frase.
        while partes and partes[0].lower() in VACIAS:
            partes.pop(0)
        if len(partes) < 2 or any(p.lower() in CALENDARIO for p in partes):
            continue
        nombre = " ".join(partes)
        if any(p.lower() in ORG_PREFIJOS for p in partes):
            organizaciones.append(nombre)
        elif len(partes) <= 4:
            personas.append(nombre)

    # Los conceptos no repiten nombres ni fechas.
    excluidas = CALENDARIO | set(_palabras(" ".join(personas + organizaciones)))
    conceptos = [p for p, _ in _claves(texto).most_common() if p not in excluidas]

    return {
        "personas": _unicos(personas, 12),
        "organizaciones": _unicos(organizaciones, 12),
        "fechas": _unicos((m.group() for m in FECHA.finditer(texto)), 12),
        "conceptos": conceptos[:6],
    }


def _tono(texto: str) -> dict:
    palabras = Counter(_palabras(texto))
    halladas = {
        tono: [p for p in dict.fromkeys(lista.split()) if palabras[p]]
        for tono, lista in TONOS.items()
    }
    tono = max(halladas, key=lambda t: len(halladas[t]))
    if not halladas[tono]:
        return {
            "etiqueta": "neutral",
            "explicacion": "No se detectaron palabras que marquen un tono concreto.",
        }
    muestra = ", ".join(f"«{p}»" for p in halladas[tono][:3])
    return {"etiqueta": tono, "explicacion": f"El texto usa palabras como {muestra}."}


def _acciones(texto: str) -> list[str]:
    return _unicos((_recortar(f) for f in _frases(texto) if ACCION.search(f)), 6)


def analizar_demo(texto: str, secciones: tuple[str, ...]) -> dict:
    """Devuelve todas las secciones; las no pedidas valen None."""
    funciones = {
        "resumen": _resumen,
        "entidades": _entidades,
        "tono": _tono,
        "acciones": _acciones,
    }
    return {s: f(texto) if s in secciones else None for s, f in funciones.items()}
