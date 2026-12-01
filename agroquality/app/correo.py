# =====================================================================
# AgroQuality — notificación de alertas por correo (Fase 0).
# Envío real solo si hay proveedor configurado por variables de entorno:
#   - RESEND_API_KEY (+ EMAIL_FROM)               -> Resend
#   - SMTP_HOST / SMTP_USER / SMTP_PASS / SMTP_FROM -> SMTP propio
# Sin credenciales devuelve {enviado: False, motivo}: la app nunca falla
# por no tener correo configurado. Arquitectura lista para WhatsApp luego.
# =====================================================================
import os
import json
import smtplib
import ssl
import urllib.request
from email.mime.text import MIMEText

ESM = "#2FBF71"
TINTA = "#0E1A13"
MUTED = "#5A6E63"

_SEV = {"critica": ("#C0392B", "CRÍTICA"),
        "media": ("#B8860B", "MEDIA"),
        "info": ("#2FBF71", "INFO")}


def proveedor() -> str | None:
    if os.environ.get("RESEND_API_KEY"):
        return "resend"
    if os.environ.get("SMTP_HOST"):
        return "smtp"
    return None


def construir_html(org_nombre: str, alertas: list[dict]) -> str:
    filas = ""
    for a in alertas[:20]:
        color, etq = _SEV.get(a.get("severidad", "media"), _SEV["media"])
        filas += f"""<tr>
          <td style="padding:12px 0;border-bottom:1px solid #EAEFEB;">
            <span style="display:inline-block;font:700 10px/1 monospace;letter-spacing:.08em;
                  color:#fff;background:{color};padding:4px 9px;border-radius:100px;">{etq}</span>
            <span style="color:{TINTA};font-weight:600;font-size:14px;margin-left:8px;">{a.get('titulo','')}</span>
          </td></tr>"""
    return f"""<!doctype html><html><body style="margin:0;background:#F4F7F5;font-family:Arial,sans-serif;">
      <div style="max-width:560px;margin:24px auto;background:#fff;border:1px solid #EAEFEB;border-radius:16px;overflow:hidden;">
        <div style="background:{TINTA};padding:22px 26px;">
          <div style="color:#fff;font-weight:700;font-size:16px;">Ae Quality · Alertas de calidad</div>
          <div style="color:#9DB3A5;font-size:12px;margin-top:3px;">{org_nombre}</div>
        </div>
        <div style="padding:20px 26px;">
          <p style="color:{MUTED};font-size:14px;margin:0 0 10px;">
            Se registraron <b style="color:{TINTA};">{len(alertas)}</b> alerta(s) en la última inspección.</p>
          <table style="width:100%;border-collapse:collapse;">{filas}</table>
          <p style="color:{MUTED};font-size:12px;margin-top:18px;">
            Revísalas en el panel de Ae Quality. — AutomatizaEsto</p>
        </div>
      </div></body></html>"""


def enviar(destinatarios: list[str], asunto: str, html: str) -> dict:
    prov = proveedor()
    if not prov:
        return {"enviado": False, "motivo": "sin proveedor de correo configurado"}
    destinatarios = [d for d in destinatarios if d]
    if not destinatarios:
        return {"enviado": False, "motivo": "sin destinatarios"}
    try:
        if prov == "resend":
            return _resend(destinatarios, asunto, html)
        return _smtp(destinatarios, asunto, html)
    except Exception as e:  # nunca propagar: el guardado no depende del correo
        return {"enviado": False, "motivo": f"error de envío: {e}"}


def _resend(dest: list[str], asunto: str, html: str) -> dict:
    payload = json.dumps({
        "from": os.environ.get("EMAIL_FROM", "Ae Quality <alertas@automatizaesto.com>"),
        "to": dest, "subject": asunto, "html": html,
    }).encode()
    req = urllib.request.Request(
        "https://api.resend.com/emails", data=payload,
        headers={"Authorization": f"Bearer {os.environ['RESEND_API_KEY']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return {"enviado": r.status < 300, "proveedor": "resend"}


def _smtp(dest: list[str], asunto: str, html: str) -> dict:
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", "587"))
    remitente = os.environ.get("SMTP_FROM", os.environ.get("SMTP_USER", ""))
    msg = MIMEText(html, "html", "utf-8")
    msg["Subject"] = asunto
    msg["From"] = remitente
    msg["To"] = ", ".join(dest)
    with smtplib.SMTP(host, port, timeout=20) as s:
        s.starttls(context=ssl.create_default_context())
        if os.environ.get("SMTP_USER"):
            s.login(os.environ["SMTP_USER"], os.environ.get("SMTP_PASS", ""))
        s.sendmail(remitente, dest, msg.as_string())
    return {"enviado": True, "proveedor": "smtp"}
