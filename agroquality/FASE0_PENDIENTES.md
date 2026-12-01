# Ae Quality · Fase 0 — qué quedó construido y qué depende de ti

Fecha: 2026-12-01 · Construido y probado en modo demo local.

## ✅ Construido (ya en el código)

**1. Panel ejecutivo** — `app/panel.py` + `GET /api/panel`
- KPIs (inspecciones, pallets, score de calidad, tasa de rechazo), distribución
  Good/Fair/Poor, tendencia semanal, Pareto de defectos y ranking por frigorífico.
- En la app (`static/index.html`) se añadió el panel **"Tendencia de calidad"**
  por semana al Panel del gerente, sin tocar lo que ya funcionaba.
- Calcula en Python sobre las inspecciones: **funciona aunque la migración 004
  no esté aplicada**. Las vistas de la 004 son una optimización futura.

**2. Motor de alertas** — `app/alertas.py` + `app/correo.py` + endpoints
- Reglas por defecto: pallet POOR (crítica), defecto sobre umbral (15%),
  temperatura fuera de 4–6.5 °C (crítica). Se evalúan al guardar cada inspección.
- Campana de alertas en el encabezado de la app, con contador de no leídas.
- `GET /api/alertas`, `POST /api/alertas/{id}/leer`.
- Persistencia resiliente: en SaaS escribe en `aq_alerta`; si esa tabla aún no
  existe (migración 004 pendiente), guarda en memoria y **no rompe el guardado**.
- Correo opcional (ver abajo); sin proveedor configurado, simplemente no envía.

**3. Offline real** — `static/sw.js` + cola en IndexedDB
- Service worker: la app **abre sin señal** (shell cacheado). Nunca cachea `/api/*`.
- Si se guarda una inspección sin conexión, va a una cola local y se
  **sincroniza automáticamente** al volver la red. Indicador "📴 Offline · N por
  sincronizar" en el encabezado. El trabajo del inspector nunca se pierde.

Nada de lo anterior rompe compatibilidad: 17 rutas API, todas las anteriores intactas.

---

## 📋 Pendiente — requiere acción tuya

### 1. Aplicar la migración 004 en Supabase (SQL Editor)
Archivo: `agroquality/supabase/migrations/004_panel_ejecutivo_alertas.sql`.
Crea `aq_alerta`, `aq_alerta_regla` y las vistas agregadas. Es aditiva e idempotente.
Hasta aplicarla, el panel funciona igual y las alertas viven en memoria (se reinician
con el servidor). Tras aplicarla, las alertas se persisten por organización.

### 2. Correo de alertas (opcional, recomendado)
En el entorno de Render, define **una** de estas opciones:
- **Resend** (más simple): `RESEND_API_KEY` y `EMAIL_FROM`
  (ej. `Ae Quality <alertas@automatizaesto.com>`).
- **SMTP propio**: `SMTP_HOST`, `SMTP_PORT` (587), `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`.
- Opcional: `ALERTAS_EMAIL` = correo que recibe las alertas (si no, va al del usuario).
Solo se notifican las alertas **críticas**. Sin estas variables, no se envía correo
y la app funciona igual (las alertas se ven en la campana).

### 3. Infraestructura — sacar Render del plan free
El plan gratuito duerme el servicio ~15 min; la primera visita tarda ~50 s, lo que
en una demo mata la conversión. Opciones: plan Starter (~USD 7/mes) o un keep-alive.
El offline ayuda al inspector, pero el gerente que entra al panel necesita el servicio despierto.

### 4. Probar en producción
Tras aplicar la 004 y desplegar: entra al Panel del gerente (verás la tendencia),
genera una inspección con un pallet POOR y confirma que aparece en la campana.

---

## Nota de arquitectura
La IA (resumen ejecutivo, chat analista) es la Fase 1 y **no** se tocó aquí: su
arquitectura ya está contemplada (correo.py deja el patrón de proveedor
intercambiable). La predicción de rechazos (Fase 3) sigue necesitando el módulo de
arribos para cerrar el ciclo origen→destino.
