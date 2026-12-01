# =====================================================================
# AgroQuality — Motor de alertas (Fase 0).
# Evalúa reglas sobre cada inspección guardada y genera alertas.
#
# Diseño:
#   - Reglas por defecto en código (sirven aunque no exista la tabla
#     aq_alerta_regla de la migración 004). En SaaS se pueden añadir
#     reglas propias por organización en esa tabla.
#   - Persistencia resiliente: en SaaS escribe en aq_alerta; si la tabla
#     aún no existe (migración 004 no aplicada), cae a un buffer en RAM
#     y NO rompe el guardado de la inspección.
#   - Notificación por correo: opcional, vía correo.py (no-op sin SMTP).
# =====================================================================
import uuid
from collections import deque
from datetime import datetime

import httpx

import config

# Buffer en RAM (demo, y fallback si aq_alerta no existe todavía).
# Clave: org_id -> deque de alertas (más recientes primero).
_RAM: dict[str, deque] = {}
_MAX_RAM = 200

_HEADERS = {
    "apikey": config.SUPABASE_SERVICE_KEY,
    "Authorization": f"Bearer {config.SUPABASE_SERVICE_KEY}",
    "Content-Type": "application/json",
}

# --- Reglas por defecto (umbral conservador, auditable) -----------------
# tipo: score_poor | defecto_pct | temp_rango
REGLAS_DEFAULT = [
    {"tipo": "score_poor", "severidad": "critica",
     "titulo": "Pallet con score POOR"},
    {"tipo": "defecto_pct", "severidad": "media", "umbral": 15.0,
     "titulo": "Defecto sobre umbral"},
    {"tipo": "temp_rango", "severidad": "critica", "min": 4.0, "max": 6.5,
     "titulo": "Temperatura fuera de rango"},
]


def _num(v, d=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def evaluar(inspeccion: dict, reglas: list | None = None) -> list[dict]:
    """Devuelve la lista de alertas que dispara esta inspección."""
    reglas = reglas or REGLAS_DEFAULT
    lote = inspeccion.get("lote") or inspeccion.get("codigo") or "s/código"
    alertas = []
    for p in inspeccion.get("pallets", []) or []:
        pcod = p.get("codigo") or "pallet"
        score = p.get("pallet_score")
        for r in reglas:
            t = r["tipo"]
            if t == "score_poor" and score == "poor":
                alertas.append(_mk(r, lote, f"{pcod} · {lote}",
                                   {"pallet": pcod, "score": "poor"}))
            elif t == "defecto_pct":
                pct = _num(p.get("pct_condicion"), 0) + _num(p.get("pct_calidad"), 0)
                if pct >= r.get("umbral", 15):
                    alertas.append(_mk(r, lote, f"{pcod} · {pct:.1f}% defecto",
                                       {"pallet": pcod, "pct": round(pct, 1),
                                        "umbral": r.get("umbral")}))
            elif t == "temp_rango":
                temp = _num(p.get("temp_prom"))
                if temp is not None and (temp < r.get("min", 4) or temp > r.get("max", 6.5)):
                    alertas.append(_mk(r, lote, f"{pcod} · {temp:.1f} °C",
                                       {"pallet": pcod, "temp": temp,
                                        "rango": [r.get("min"), r.get("max")]}))
    return alertas


def _mk(regla: dict, lote: str, titulo_extra: str, detalle: dict) -> dict:
    return {
        "severidad": regla.get("severidad", "media"),
        "titulo": f"{regla['titulo']}: {titulo_extra}",
        "tipo": regla["tipo"],
        "lote": lote,
        "detalle": detalle,
    }


def registrar(org_id: str, inspeccion_id: str | None, alertas: list[dict]) -> list[dict]:
    """Persiste las alertas (SaaS -> aq_alerta, con fallback a RAM)."""
    if not alertas:
        return []
    ahora = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    filas = [{
        "id": uuid.uuid4().hex[:12],
        "org_id": org_id,
        "inspeccion_id": inspeccion_id,
        "severidad": a["severidad"],
        "titulo": a["titulo"],
        "detalle": a.get("detalle"),
        "leida": False,
        "creado_en": ahora,
    } for a in alertas]

    if config.MODO_SAAS:
        try:
            with httpx.Client(timeout=15) as c:
                r = c.post(f"{config.SUPABASE_URL}/rest/v1/aq_alerta",
                           headers=_HEADERS, json=filas)
                r.raise_for_status()
            return filas
        except Exception:
            # aq_alerta aún no existe (migración 004 pendiente) o error de red:
            # no rompemos el guardado; guardamos en RAM como respaldo.
            pass
    _buf(org_id).extendleft(reversed(filas))
    return filas


def listar(org_id: str, solo_no_leidas: bool = False, limite: int = 50) -> list[dict]:
    if config.MODO_SAAS:
        try:
            params = {"select": "*", "org_id": f"eq.{org_id}",
                      "order": "creado_en.desc", "limit": str(limite)}
            if solo_no_leidas:
                params["leida"] = "eq.false"
            with httpx.Client(timeout=15) as c:
                r = c.get(f"{config.SUPABASE_URL}/rest/v1/aq_alerta",
                          headers=_HEADERS, params=params)
                r.raise_for_status()
            return r.json()
        except Exception:
            pass
    out = list(_buf(org_id))
    if solo_no_leidas:
        out = [a for a in out if not a.get("leida")]
    return out[:limite]


def marcar_leida(org_id: str, alerta_id: str) -> bool:
    if config.MODO_SAAS:
        try:
            with httpx.Client(timeout=15) as c:
                r = c.patch(f"{config.SUPABASE_URL}/rest/v1/aq_alerta",
                            headers=_HEADERS, json={"leida": True},
                            params={"id": f"eq.{alerta_id}", "org_id": f"eq.{org_id}"})
                r.raise_for_status()
            return True
        except Exception:
            pass
    for a in _buf(org_id):
        if a["id"] == alerta_id:
            a["leida"] = True
            return True
    return False


def _buf(org_id: str) -> deque:
    if org_id not in _RAM:
        _RAM[org_id] = deque(maxlen=_MAX_RAM)
    return _RAM[org_id]
