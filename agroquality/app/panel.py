# =====================================================================
# AgroQuality — Panel ejecutivo (Fase 0).
# Agrega las inspecciones de una organización en KPIs, tendencia semanal,
# Pareto de defectos y distribución de scores.
#
# Diseño: cálculo en Python sobre las inspecciones ya normalizadas
# (misma forma en demo y SaaS). NO depende de las vistas de la migración
# 004 — así el panel funciona aunque la migración aún no esté aplicada.
# Para volúmenes de miles de pallets esto es sobrado; si algún día crece,
# se sustituye por las vistas agregadas sin tocar el frontend.
# =====================================================================
from collections import defaultdict
from datetime import date, datetime

from seed import score_de


def _semana_iso(fecha: str | None) -> str | None:
    """'2026-06-13' -> '2026-W24' (lunes de esa semana ISO)."""
    if not fecha:
        return None
    try:
        d = datetime.fromisoformat(str(fecha)[:10]).date()
    except ValueError:
        return None
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def _num(v, defecto=0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return defecto


def resumen(inspecciones: list) -> dict:
    """Construye el payload completo del panel a partir de las inspecciones."""
    n_insp = len(inspecciones)
    pallets_tot = 0
    dist = {"good": 0, "fair": 0, "poor": 0}
    suma_score = 0.0
    por_semana = defaultdict(lambda: {"suma": 0.0, "n": 0, "good": 0, "fair": 0, "poor": 0})
    defectos = defaultdict(lambda: {"ocurrencias": 0, "suma_pct": 0.0, "max_pct": 0.0})
    por_frigo = defaultdict(lambda: {"suma": 0.0, "n": 0, "poor": 0})

    for ins in inspecciones:
        sem = _semana_iso(ins.get("fecha_frigorifico") or ins.get("creado_en"))
        frigo = ins.get("frigorifico") or "—"
        for p in ins.get("pallets", []) or []:
            pallets_tot += 1
            ptot = _num(p.get("pct_total"), _num(p.get("pct_calidad")) + _num(p.get("pct_condicion")))
            sc = p.get("pallet_score") or score_de(ptot)
            if sc not in dist:
                sc = "fair"
            dist[sc] += 1
            suma_score += ptot
            if sem:
                b = por_semana[sem]
                b["suma"] += ptot; b["n"] += 1; b[sc] += 1
            fb = por_frigo[frigo]
            fb["suma"] += ptot; fb["n"] += 1; fb["poor"] += 1 if sc == "poor" else 0
            # Pareto: usa la lista 'defectos' si existe; si no, el defecto_principal.
            lista = p.get("defectos") or []
            if lista:
                for d in lista:
                    nom = (d or {}).get("nombre") or "Sin clasificar"
                    pct = _num((d or {}).get("pct"))
                    db = defectos[nom]
                    db["ocurrencias"] += 1
                    db["suma_pct"] += pct
                    db["max_pct"] = max(db["max_pct"], pct)
            elif p.get("defecto_principal"):
                db = defectos[p["defecto_principal"]]
                db["ocurrencias"] += 1
                db["suma_pct"] += ptot
                db["max_pct"] = max(db["max_pct"], ptot)

    # --- KPIs ---
    score_prom = round(suma_score / pallets_tot, 2) if pallets_tot else 0.0
    tasa_rechazo = round(dist["poor"] / pallets_tot * 100, 1) if pallets_tot else 0.0
    # "Score de calidad" presentado como 100 - defecto promedio (mayor = mejor).
    score_calidad = round(max(0.0, 100.0 - score_prom), 1)

    # --- Serie semanal ordenada ---
    serie = []
    for sem in sorted(por_semana):
        b = por_semana[sem]
        serie.append({
            "semana": sem,
            "score_defecto": round(b["suma"] / b["n"], 2) if b["n"] else 0,
            "score_calidad": round(max(0.0, 100.0 - b["suma"] / b["n"]), 1) if b["n"] else 0,
            "pallets": b["n"], "good": b["good"], "fair": b["fair"], "poor": b["poor"],
        })

    # --- Pareto (top 8 por ocurrencias) ---
    pareto = sorted(
        ({"defecto": k,
          "ocurrencias": v["ocurrencias"],
          "pct_promedio": round(v["suma_pct"] / v["ocurrencias"], 2) if v["ocurrencias"] else 0,
          "pct_maximo": round(v["max_pct"], 2)}
         for k, v in defectos.items()),
        key=lambda x: x["ocurrencias"], reverse=True)[:8]

    # --- Ranking por frigorífico ---
    frigos = sorted(
        ({"frigorifico": k,
          "pallets": v["n"],
          "score_calidad": round(max(0.0, 100.0 - v["suma"] / v["n"]), 1) if v["n"] else 0,
          "poor": v["poor"]}
         for k, v in por_frigo.items() if k != "—"),
        key=lambda x: x["pallets"], reverse=True)[:6]

    return {
        "generado_en": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "kpis": {
            "inspecciones": n_insp,
            "pallets": pallets_tot,
            "score_calidad": score_calidad,
            "tasa_rechazo": tasa_rechazo,
        },
        "distribucion": dist,
        "serie_semanal": serie,
        "pareto_defectos": pareto,
        "frigorificos": frigos,
    }
