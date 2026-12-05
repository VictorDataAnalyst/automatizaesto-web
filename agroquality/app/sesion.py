# =====================================================================
# AgroQuality — sesión única por cuenta.
# Cada JWT de Supabase trae el claim "session_id". Guardamos cuál es la
# sesión activa de cada usuario en aq_sesion_activa; cualquier otra recibe
# 409 "sesion_reemplazada". El frontend decide con el usuario:
#   - continuar aquí  -> reclamar(forzar=True): pasa a ser la activa y se
#                        revocan los refresh tokens de las demás sesiones.
#   - seguir en el otro -> el frontend cierra la sesión local.
# Una sesión sin actividad por SESION_INACTIVA_MIN se considera abandonada
# (laptop cerrada, pestaña olvidada) y se reemplaza sin preguntar.
# =====================================================================
import time
from datetime import datetime, timezone, timedelta

import httpx
from fastapi import HTTPException

import config

_TABLA = "aq_sesion_activa"
_CACHE_S = 10          # cuánto confiamos en lo leído de la BD (por proceso)
_TOQUE_S = 60          # cada cuánto actualizamos visto_en
_cache: dict = {}      # user_id -> (fila|None, leido_en)


def _h():
    return {"apikey": config.SUPABASE_SERVICE_KEY,
            "Authorization": f"Bearer {config.SUPABASE_SERVICE_KEY}",
            "Content-Type": "application/json"}


def _url():
    return f"{config.SUPABASE_URL}/rest/v1/{_TABLA}"


def _ahora():
    return datetime.now(timezone.utc)


def _parse(ts):
    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except Exception:
        return None


def _leer(user_id: str, fresco=False):
    c = _cache.get(user_id)
    if c and not fresco and time.time() - c[1] < _CACHE_S:
        return c[0]
    with httpx.Client(timeout=10) as cl:
        r = cl.get(_url(), headers=_h(), params={"select": "*", "user_id": f"eq.{user_id}"})
    r.raise_for_status()
    filas = r.json()
    fila = filas[0] if filas else None
    _cache[user_id] = (fila, time.time())
    return fila


def _guardar(user_id, session_id, dispositivo):
    fila = {"user_id": user_id, "session_id": session_id,
            "dispositivo": (dispositivo or "")[:80] or None,
            "visto_en": _ahora().isoformat()}
    with httpx.Client(timeout=10) as cl:
        r = cl.post(_url(), headers={**_h(), "Prefer": "resolution=merge-duplicates,return=minimal"},
                    params={"on_conflict": "user_id"}, json=fila)
    r.raise_for_status()
    _cache[user_id] = (fila, time.time())


def _tocar(user_id, fila):
    ts = _ahora().isoformat()
    try:
        with httpx.Client(timeout=5) as cl:
            cl.patch(_url(), headers={**_h(), "Prefer": "return=minimal"},
                     params={"user_id": f"eq.{user_id}", "session_id": f"eq.{fila['session_id']}"},
                     json={"visto_en": ts})
        fila["visto_en"] = ts
    except Exception:
        pass  # el latido es best-effort


def _activa(fila) -> bool:
    v = _parse(fila.get("visto_en"))
    return bool(v) and _ahora() - v < timedelta(minutes=config.SESION_INACTIVA_MIN)


def _info(fila):
    return {"dispositivo": fila.get("dispositivo") or "otro dispositivo",
            "visto_en": fila.get("visto_en")}


def aplica(user: dict) -> bool:
    return bool(config.MODO_SAAS and config.SESION_UNICA and user.get("session_id"))


def validar(user: dict):
    """Se llama en cada request autenticada. Lanza 409 si esta sesión fue reemplazada."""
    if not aplica(user):
        return
    uid, sid = user["user_id"], user["session_id"]
    try:
        fila = _leer(uid)
    except httpx.HTTPError:
        return  # si la tabla no responde, no bloqueamos el trabajo del usuario
    if fila is None:
        try:
            _guardar(uid, sid, None)   # primera vez (o tabla recién creada): queda como activa
        except httpx.HTTPError:
            pass
        return
    if fila["session_id"] == sid:
        v = _parse(fila.get("visto_en"))
        if not v or (_ahora() - v).total_seconds() > _TOQUE_S:
            _tocar(uid, fila)
        return
    # Puede ser una lectura en caché vieja: confirmamos contra la BD antes de expulsar.
    try:
        fila = _leer(uid, fresco=True)
    except httpx.HTTPError:
        return
    if fila and fila["session_id"] != sid:
        raise HTTPException(409, {"codigo": "sesion_reemplazada", **_info(fila)})


def reclamar(user: dict, token: str, dispositivo: str | None, forzar: bool) -> dict:
    """Al entrar: deja esta sesión como la activa, o informa el conflicto."""
    if not aplica(user):
        return {"ok": True}
    uid, sid = user["user_id"], user["session_id"]
    fila = _leer(uid, fresco=True)
    otra = fila and fila["session_id"] != sid
    if otra and _activa(fila) and not forzar:
        return {"ok": False, "conflicto": True, **_info(fila)}
    _guardar(uid, sid, dispositivo)
    if otra:
        _revocar_otras(token)
    return {"ok": True}


def liberar(user: dict):
    """Al cerrar sesión: libera el lugar para que otro dispositivo entre sin aviso."""
    if not aplica(user):
        return
    with httpx.Client(timeout=10) as cl:
        cl.delete(_url(), headers=_h(),
                  params={"user_id": f"eq.{user['user_id']}", "session_id": f"eq.{user['session_id']}"})
    _cache.pop(user["user_id"], None)


def _revocar_otras(token: str):
    """Revoca los refresh tokens de las demás sesiones del usuario (GoTrue scope=others).
    Así el otro dispositivo no puede renovar su sesión; el 409 cubre el tiempo
    que le quede a su access token."""
    try:
        with httpx.Client(timeout=10) as cl:
            cl.post(f"{config.SUPABASE_URL}/auth/v1/logout", params={"scope": "others"},
                    headers={"apikey": config.SUPABASE_ANON_KEY or config.SUPABASE_SERVICE_KEY,
                             "Authorization": f"Bearer {token}"})
    except httpx.HTTPError:
        pass
