# =====================================================================
# AutomatizaEsto AI — inteligencia sobre los datos de calidad (Fase 1).
#
# Diseño (mismo patrón que correo.py): proveedor intercambiable.
#   - Con ANTHROPIC_API_KEY  -> narrativa generada por Claude.
#   - Sin clave              -> resumen DETERMINISTA a partir de los números
#                               reales del panel (costo cero, siempre disponible).
# El chat analista requiere proveedor LLM; sin clave responde con un aviso claro.
#
# Regla de oro: la IA NO inventa cifras. Recibe los agregados ya calculados
# por panel.py y solo los redacta/explica. Nada de alucinaciones numéricas.
# =====================================================================
import os
import json
import urllib.request

MODELO = os.environ.get("AI_MODELO", "claude-3-5-haiku-latest")


def proveedor() -> str | None:
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    return None


# ---------------------------------------------------------------------
# Resumen ejecutivo
# ---------------------------------------------------------------------
def resumen_ejecutivo(panel: dict) -> dict:
    """Devuelve {texto, fuente}. 'fuente' = 'ia' | 'automatico'."""
    base = _resumen_determinista(panel)
    if proveedor() != "anthropic":
        return {"texto": base, "fuente": "automatico"}
    try:
        prompt = (
            "Eres el analista de calidad de una agroexportadora. Con estos datos "
            "de la campaña (ya calculados, NO inventes cifras nuevas), escribe un "
            "resumen ejecutivo de 3 a 4 frases para la gerencia, en español neutro, "
            "directo y sin adjetivos vacíos. Señala lo más accionable.\n\n"
            f"Datos:\n{json.dumps(panel, ensure_ascii=False)}\n\n"
            f"Borrador determinista de referencia (puedes mejorarlo):\n{base}"
        )
        texto = _claude(prompt, max_tokens=320)
        return {"texto": texto.strip(), "fuente": "ia"}
    except Exception:
        return {"texto": base, "fuente": "automatico"}


def _resumen_determinista(p: dict) -> str:
    k = p.get("kpis", {})
    serie = p.get("serie_semanal", [])
    pareto = p.get("pareto_defectos", [])
    frigos = p.get("frigorificos", [])
    if not k.get("pallets"):
        return "Aún no hay inspecciones cerradas en el período. En cuanto cargues la primera, aquí verás el resumen de la campaña."

    partes = []
    partes.append(
        f"En el período se auditaron {k.get('pallets', 0)} pallets en "
        f"{k.get('inspecciones', 0)} inspección(es), con un score de calidad promedio "
        f"de {k.get('score_calidad', 0)} y una tasa de rechazo del {k.get('tasa_rechazo', 0)}%."
    )
    # tendencia
    if len(serie) >= 2:
        d = round(serie[-1]["score_calidad"] - serie[-2]["score_calidad"], 1)
        if d > 0.5:
            partes.append(f"La calidad mejoró {d} puntos frente a la semana anterior.")
        elif d < -0.5:
            partes.append(f"Atención: la calidad bajó {abs(d)} puntos frente a la semana anterior.")
        else:
            partes.append("La calidad se mantuvo estable respecto a la semana anterior.")
    # defecto principal
    if pareto:
        top = pareto[0]
        partes.append(
            f"El defecto más frecuente es «{top['defecto']}» "
            f"({top['ocurrencias']} casos, {top.get('pct_promedio', 0)}% promedio); "
            "concentrar ahí la revisión reduce el rechazo más rápido."
        )
    # frigorífico con más rechazo
    peor = max(frigos, key=lambda f: f.get("poor", 0), default=None)
    if peor and peor.get("poor", 0) > 0:
        partes.append(f"El frigorífico «{peor['frigorifico']}» acumula la mayor cantidad de pallets POOR.")
    return " ".join(partes)


# ---------------------------------------------------------------------
# Chat analista (requiere proveedor LLM)
# ---------------------------------------------------------------------
def chat(pregunta: str, panel: dict, contexto: dict | None = None) -> dict:
    """Responde sobre los datos ya agregados. {texto, fuente, disponible}."""
    if proveedor() != "anthropic":
        return {"disponible": False, "fuente": "automatico",
                "texto": "El chat analista necesita la IA configurada. Mientras tanto, "
                         "el resumen automático y el panel ya te dan la foto completa."}
    try:
        datos = {"panel": panel, **(contexto or {})}
        prompt = (
            "Eres el analista de calidad de una agroexportadora. Responde la pregunta "
            "del gerente USANDO SOLO estos datos ya calculados; si la respuesta no está "
            "en los datos, dilo con honestidad en vez de inventar. Español neutro, breve "
            "y con la cifra exacta cuando exista.\n\n"
            f"Datos disponibles:\n{json.dumps(datos, ensure_ascii=False)}\n\n"
            f"Pregunta: {pregunta}"
        )
        return {"disponible": True, "fuente": "ia", "texto": _claude(prompt, max_tokens=400).strip()}
    except Exception as e:
        return {"disponible": False, "fuente": "automatico",
                "texto": f"No pude consultar la IA en este momento ({e})."}


# ---------------------------------------------------------------------
# Cliente mínimo de Claude (sin SDK; solo urllib)
# ---------------------------------------------------------------------
def _claude(prompt: str, max_tokens: int = 400) -> str:
    payload = json.dumps({
        "model": MODELO,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=payload,
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                 "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    # content es una lista de bloques; tomamos el texto.
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
